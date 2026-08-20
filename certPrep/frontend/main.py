"""Minimal FastAPI proxy for a deployed A2A agent (Agent Runtime).

The browser talks ONLY to this proxy (same origin, no CORS, no GCP creds in the
browser). The proxy authenticates with Application Default Credentials and
forwards chat to the deployed agent over the A2A protocol, returning replies as
structured parts the chat UI knows how to show:

  * {"kind": "text", "text": ...}  -> a normal chat bubble
  * {"kind": "a2ui", "data": ...}  -> one A2UI message (beginRendering /
    surfaceUpdate); static/index.html renders these as a card.
"""

import os
import uuid

import google.auth
import google.auth.transport.requests
import httpx
from a2a.client import ClientConfig, ClientFactory
from a2a.types import AgentCard, Message, Part, Role, SendMessageRequest
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from google.protobuf.json_format import MessageToDict, ParseDict

RESOURCE = os.environ["AGENT_ENGINE_RESOURCE_NAME"]
AGENT_DIRECTORY = os.environ.get("AGENT_DIRECTORY", "app")
LOCATION = RESOURCE.split("/locations/")[1].split("/")[0]

A2A_BASE = (
    f"https://{LOCATION}-aiplatform.googleapis.com/reasoningEngines/v1/"
    f"{RESOURCE}/api/a2a/{AGENT_DIRECTORY}"
)
A2A_CARD_URL = f"{A2A_BASE}/.well-known/agent-card.json"

_A2UI_MIME = "application/json+a2ui"


def _auth_headers() -> dict[str, str]:
    creds, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    creds.refresh(google.auth.transport.requests.Request())
    return {
        "Authorization": f"Bearer {creds.token}",
        "Content-Type": "application/json",
    }


app = FastAPI()


@app.exception_handler(Exception)
async def _json_errors(request: Request, exc: Exception):
    print(f"DEBUG Error: {type(exc).__name__}: {exc}")
    return JSONResponse(
        status_code=200,
        content={
            "parts": [{"kind": "text", "text": f"Error: {type(exc).__name__}: {exc}"}]
        },
    )


_contexts: dict[str, str] = {}
_card: AgentCard | None = None


async def _get_card(client: httpx.AsyncClient) -> AgentCard:
    global _card
    if _card is None:
        resp = await client.get(A2A_CARD_URL)
        resp.raise_for_status()
        card_data = resp.json()
        print(f"DEBUG card_data: {list(card_data.keys())}")
        if hasattr(AgentCard, "DESCRIPTOR"):
            _card = ParseDict(card_data, AgentCard(), ignore_unknown_fields=True)
        elif hasattr(AgentCard, "model_validate"):
            _card = AgentCard.model_validate(card_data)
        else:
            _card = AgentCard(**card_data)
    return _card


def _extract_parts(parts) -> list[dict]:
    out: list[dict] = []
    if isinstance(parts, (list, tuple)):
        items = parts
    else:
        items = [parts]

    for p in items:
        if hasattr(p, "DESCRIPTOR"):
            d = MessageToDict(p)
        elif hasattr(p, "model_dump"):
            d = p.model_dump()
        elif isinstance(p, dict):
            d = p
        else:
            d = {}

        print(f"DEBUG part dict: {d}")

        if isinstance(d, dict):
            text = d.get("text")
            if text:
                out.append({"kind": "text", "text": text})
            elif "data" in d and isinstance(d["data"], dict):
                data_obj = d["data"]
                meta = data_obj.get("metadata") or {}
                mime = meta.get("mimeType") if isinstance(meta, dict) else None
                inner_data = data_obj.get("data")
                if mime == _A2UI_MIME and inner_data is not None:
                    out.append({"kind": "a2ui", "data": inner_data})
                elif inner_data is not None:
                    out.append({"kind": "text", "text": str(inner_data)})
            elif "file" in d and isinstance(d["file"], dict):
                uri = d["file"].get("uri")
                if uri:
                    out.append({"kind": "text", "text": uri})
    return out


def _inspect_obj(obj, parts: list[dict], user_id: str):
    if obj is None:
        return
    if isinstance(obj, tuple):
        for sub in obj:
            _inspect_obj(sub, parts, user_id)
        return

    print(f"DEBUG inspect_obj type: {type(obj)}")

    art = getattr(obj, "artifact_update", None) or getattr(obj, "artifact", None)
    if art:
        context_id = getattr(art, "context_id", None)
        if context_id:
            _contexts[user_id] = context_id
        artifact_obj = getattr(art, "artifact", art)
        parts_list = getattr(artifact_obj, "parts", None)
        if parts_list:
            parts.extend(_extract_parts(parts_list))

    msg_obj = getattr(obj, "message", None)
    if msg_obj:
        parts_list = getattr(msg_obj, "parts", None)
        if parts_list:
            parts.extend(_extract_parts(parts_list))

    task_obj = getattr(obj, "task", None)
    if task_obj:
        context_id = getattr(task_obj, "context_id", None)
        if context_id:
            _contexts[user_id] = context_id
        history = getattr(task_obj, "history", None) or []
        for h in history:
            r = getattr(h, "role", None)
            if str(r).lower() in ("agent", "role_agent", "2"):
                parts_list = getattr(h, "parts", None)
                if parts_list:
                    parts.extend(_extract_parts(parts_list))
        artifacts = getattr(task_obj, "artifacts", None) or []
        for a in artifacts:
            parts_list = getattr(a, "parts", None)
            if parts_list:
                parts.extend(_extract_parts(parts_list))


@app.post("/chat")
async def chat(req: Request):
    body = await req.json()
    message = body.get("message", "")
    user_id = body.get("user_id") or "web-user"
    parts: list[dict] = []

    async with httpx.AsyncClient(headers=_auth_headers(), timeout=120) as client:
        card = await _get_card(client)
        factory = ClientFactory(ClientConfig(httpx_client=client))
        a2a_client = factory.create(card)

        if hasattr(SendMessageRequest, "DESCRIPTOR"):
            user_role = getattr(Role, "ROLE_USER", 1)
            msg = Message(
                message_id=str(uuid.uuid4()),
                role=user_role,
                parts=[Part(text=message)],
                context_id=_contexts.get(user_id) or "",
            )
            request = SendMessageRequest(message=msg)
        else:
            user_role = getattr(Role, "ROLE_USER", getattr(Role, "USER", "user"))
            msg = Message(
                message_id=str(uuid.uuid4()),
                role=user_role,
                parts=[Part(text=message)],
                context_id=_contexts.get(user_id) or None,
            )
            request = msg

        async for event in a2a_client.send_message(request):
            print(f"DEBUG event raw: {event}")
            _inspect_obj(event, parts, user_id)

    print(f"DEBUG final parts count: {len(parts)}")
    if not parts:
        parts = [{"kind": "text", "text": "(The agent didn't return a reply.)"}]
    return JSONResponse({"parts": parts})


app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))

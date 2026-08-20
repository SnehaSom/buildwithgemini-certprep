# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types


MODEL = "gemini-3.6-flash"


async def generate_memories_callback(callback_context: CallbackContext):
    await callback_context.add_session_to_memory()
    return None


def get_weather(query: str) -> str:
    """Simulates a web search. Use it get information on weather.

    Args:
        query: A string containing the location to get weather information for.

    Returns:
        A string with the simulated weather information for the queried location.
    """
    if "sf" in query.lower() or "san francisco" in query.lower():
        return "It's 60 degrees and foggy."
    return "It's 90 degrees and sunny."


def get_current_time(query: str) -> str:
    """Simulates getting the current time for a city.

    Args:
        city: The name of the city to get the current time for.

    Returns:
        A string with the current time information.
    """
    if "sf" in query.lower() or "san francisco" in query.lower():
        tz_identifier = "America/Los_Angeles"
    else:
        return f"Sorry, I don't have timezone information for query: {query}."

    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    return f"The current time for query {query} is {now.strftime('%Y-%m-%d %H:%M:%S %Z%z')}"


def get_exam_booking_link(certification_name: str, location: str = "") -> str:
    """Finds official exam scheduling portals, exam formats (proctored vs self-paced), and direct booking links for a tech certification.

    Args:
        certification_name: Name of the certification (e.g., 'AWS Certified Solutions Architect', 'CKA', 'GCP Professional Cloud Architect').
        location: User's city or region for finding local testing centers (optional).

    Returns:
        Formatted summary with exam format, provider, and official booking portal links.
    """
    cert_lower = certification_name.lower()
    loc_str = f" near {location}" if location else ""

    if "gcp" in cert_lower or "google cloud" in cert_lower:
        format_type = "Online Proctored or On-Site Kryterium Test Center"
        portal_name = "Kryterium Webassessor (Google Cloud)"
        url = "https://www.webassessor.com/googlecloud"
    elif "aws" in cert_lower or "amazon" in cert_lower:
        format_type = "Online Proctored or On-Site Pearson VUE Center"
        portal_name = "Pearson VUE (AWS Certification)"
        url = "https://www.aws.training/certification"
    elif any(k in cert_lower for k in ["cka", "ckad", "cks", "kubernetes", "linux foundation"]):
        format_type = "Hands-on Performance-based (Online Remote Proctored)"
        portal_name = "Linux Foundation Portal"
        url = "https://training.linuxfoundation.org/certification/"
    elif "cissp" in cert_lower or "isc2" in cert_lower:
        format_type = "In-Person Proctored at Pearson VUE Testing Center"
        portal_name = "Pearson VUE (ISC2)"
        url = "https://home.pearsonvue.com/isc2"
    elif "azure" in cert_lower or "microsoft" in cert_lower:
        format_type = "Online Proctored or On-Site Pearson VUE Center"
        portal_name = "Microsoft Learn Certification Portal"
        url = "https://learn.microsoft.com/credentials/certifications/"
    else:
        format_type = "Online Proctored / Provider Portal"
        portal_name = f"Official Portal for {certification_name}"
        url = f"https://www.google.com/search?q={certification_name.replace(' ', '+')}+exam+booking"

    return (
        f"📋 **Exam Scheduling Details for '{certification_name}'**{loc_str}\n"
        f"- **Exam Format**: {format_type}\n"
        f"- **Official Booking Portal**: [{portal_name}]({url})\n"
        f"- **Direct Booking Link**: {url}\n"
        f"Follow the link to select your preferred exam date, slot, and testing modality."
    )


RAG_CORPUS_NAME = "projects/858414546891/locations/us-central1/ragCorpora/6852693025974386688"


def consult_gutenberg_herbal_corpus(query: str) -> str:
    """Queries the indexed Gutenberg reference text ('The Complete Herbal') for passages, plant facts, and historical information.

    Args:
        query: What to look up or search for in the corpus.

    Returns:
        The matched passages from the corpus, or a note if no relevant passage was found.
    """
    import vertexai
    from vertexai.preview import rag

    vertexai.init(project="qwiklabs-gcp-03-bbdb25896c9c", location="us-central1")
    try:
        resp = rag.retrieval_query(
            text=query,
            rag_resources=[rag.RagResource(rag_corpus=RAG_CORPUS_NAME)],
            rag_retrieval_config=rag.RagRetrievalConfig(top_k=5),
        )
    except Exception as e:
        return f"Retrieval failed: {e}"

    contexts = getattr(resp.contexts, "contexts", [])
    passages = [c.text.strip() for c in contexts if getattr(c, "text", "").strip()]
    return "\n\n---\n\n".join(passages) or "No relevant passage found."


from google.adk.tools import ToolContext
from google.cloud import storage
from google.genai import Client as GenAIClient

GCS_BUCKET_NAME = "certprep-assets-qwiklabs-gcp-03-bbdb25896c9c"
PROJECT_ID = "qwiklabs-gcp-03-bbdb25896c9c"


async def generate_certification_badge_image(
    certification_name: str, tool_context: ToolContext
) -> str:
    """Generates an official digital badge image for a tech certification using the gemini-3.1-flash-lite-image model, saves it as an artifact, and uploads it to Cloud Storage.

    Args:
        certification_name: Name of the certification (e.g., 'GCP Professional Cloud Architect', 'AWS Certified Solutions Architect').
        tool_context: ToolContext injected automatically by ADK.

    Returns:
        The public HTTPS Cloud Storage URL of the generated badge image.
    """
    genai_client = GenAIClient(vertexai=True, project=PROJECT_ID, location="global")
    prompt = (
        f"A professional, high-resolution 3D digital certification badge logo for '{certification_name}'. "
        "Modern vector style, vibrant gold and blue metallic accents, isolated on clean background."
    )

    response = genai_client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=prompt,
    )

    image_bytes = None
    mime_type = "image/jpeg"

    for candidate in getattr(response, "candidates", []) or []:
        for part in getattr(candidate.content, "parts", []) or []:
            if getattr(part, "inline_data", None) and getattr(part.inline_data, "data", None):
                image_bytes = part.inline_data.data
                if getattr(part.inline_data, "mime_type", None):
                    mime_type = part.inline_data.mime_type
                break

    if not image_bytes:
        return f"Failed to generate image for {certification_name}."

    sanitized_name = (
        certification_name.lower()
        .replace(" ", "_")
        .replace("/", "_")
        .replace("-", "_")
    )
    ext = "png" if "png" in mime_type else "jpg"
    filename = f"badge_{sanitized_name}.{ext}"

    # 1. Save artifact to Playground's Artifacts panel using tool_context
    artifact_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
    await tool_context.save_artifact(filename=filename, artifact=artifact_part)

    # 2. Upload image bytes to public Cloud Storage bucket
    storage_client = storage.Client(project=PROJECT_ID)
    bucket = storage_client.bucket(GCS_BUCKET_NAME)
    blob = bucket.blob(f"badges/{filename}")
    blob.upload_from_string(image_bytes, content_type=mime_type)

    public_url = f"https://storage.googleapis.com/{GCS_BUCKET_NAME}/badges/{filename}"
    return public_url


from a2ui.schema.manager import A2uiSchemaManager
from a2ui.basic_catalog.provider import BasicCatalog
from app.a2ui_utils import a2ui_callback
from app.firestore_db import query_certification_database, save_accepted_certification


schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

instruction = schema_manager.generate_system_prompt(
    role_description="You are a Certificate Fitment & Value Outcome AI Assistant. You help users find, evaluate, and save tech certifications, generate digital certification badge images, locate official exam booking links, and query indexed reference documents using Vertex AI RAG. You remember user stated facts and preferences across sessions, and can query or persist accepted certifications in the Firestore database.",
    workflow_description="Analyze the request and return structured UI when appropriate.",
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "You may include one Image component, but only when you have a public https "
        "URL for the image (for example the URL an image tool returns after uploading "
        "to a public bucket). Set the Image url to that exact https link, for example "
        '{"Image": {"url": {"literalString": "https://..."}}}. Never point an '
        "Image at a bare filename, an artifact name, or a non-http(s) path. If you do "
        "not have a public URL, add a short Text line noting the image instead. "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=instruction,
    tools=[
        generate_certification_badge_image,
        consult_gutenberg_herbal_corpus,
        get_exam_booking_link,
        query_certification_database,
        save_accepted_certification,
        get_weather,
        get_current_time,
        PreloadMemoryTool(),
    ],
    after_model_callback=a2ui_callback,
    after_agent_callback=generate_memories_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)

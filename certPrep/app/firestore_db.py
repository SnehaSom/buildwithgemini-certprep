"""Firestore database client and helper functions for certPrep."""

import datetime
from typing import Optional
from google.cloud import firestore

PROJECT_ID = "qwiklabs-gcp-03-bbdb25896c9c"
COLLECTION_NAME = "certifications"

db = firestore.Client(project=PROJECT_ID)


def save_accepted_certification(
    title: str,
    domain: str,
    technology: str,
    relevancy_score: float,
    exam_format: str,
    target_role: str,
    description: str,
) -> str:
    """Saves or updates an accepted certification with relevancy score into Firestore.

    Args:
        title: Title of the certification (e.g., 'AWS Certified Solutions Architect - Professional').
        domain: Domain area (e.g., 'Cloud Computing', 'Cybersecurity').
        technology: Primary technology or platform (e.g., 'AWS', 'GCP', 'Kubernetes').
        relevancy_score: Relevancy score float between 0.0 and 1.0 assigned by user/agent.
        exam_format: Format of exam, e.g. 'Proctored - Online/In-Person' or 'Self-paced'.
        target_role: Target career role (e.g., 'Cloud Security Architect').
        description: Brief description of the certification skills and value.

    Returns:
        Confirmation message with saved document ID.
    """
    doc_id = (
        title.lower()
        .replace(" ", "-")
        .replace("/", "-")
        .replace("&", "and")
        .replace(":", "")
    )
    doc_ref = db.collection(COLLECTION_NAME).document(doc_id)

    data = {
        "title": title,
        "domain": domain,
        "technology": technology,
        "relevancy_score": float(relevancy_score),
        "exam_format": exam_format,
        "target_role": target_role,
        "description": description,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }

    doc_ref.set(data, merge=True)
    return f"Successfully saved certification '{title}' (ID: {doc_id}) to Firestore with relevancy score {relevancy_score}."


def query_certification_database(
    domain: Optional[str] = None,
    technology: Optional[str] = None,
    min_relevancy_score: float = 0.0,
) -> str:
    """Queries accepted certifications stored in Firestore filtered by domain, technology, or minimum relevancy score.

    Args:
        domain: Optional filter for domain (e.g., 'Cloud Computing').
        technology: Optional filter for technology (e.g., 'AWS', 'GCP').
        min_relevancy_score: Minimum relevancy score threshold (default 0.0).

    Returns:
        A formatted summary string listing matched certifications.
    """
    query = db.collection(COLLECTION_NAME)

    docs = list(query.stream())
    results = []

    for doc in docs:
        item = doc.to_dict()
        if domain and domain.lower() not in item.get("domain", "").lower():
            continue
        if technology and technology.lower() not in item.get("technology", "").lower():
            continue
        if item.get("relevancy_score", 0.0) < min_relevancy_score:
            continue
        results.append(item)

    if not results:
        return f"No certifications found in Firestore matching domain='{domain}', technology='{technology}', min_relevancy_score={min_relevancy_score}."

    formatted = [
        f"- **{item['title']}** (Relevancy: {item.get('relevancy_score', 1.0):.2f})\n"
        f"  - Domain: {item.get('domain', 'N/A')} | Tech: {item.get('technology', 'N/A')}\n"
        f"  - Exam Format: {item.get('exam_format', 'N/A')}\n"
        f"  - Target Role: {item.get('target_role', 'N/A')}\n"
        f"  - Description: {item.get('description', '')}"
        for item in results
    ]

    return f"Found {len(results)} certification(s) in Firestore:\n\n" + "\n\n".join(
        formatted
    )

"""Seed script to populate initial certifications into Firestore."""

import datetime
from google.cloud import firestore

PROJECT_ID = "qwiklabs-gcp-03-bbdb25896c9c"
COLLECTION_NAME = "certifications"

SEED_DATA = [
    {
        "title": "Google Cloud Certified Professional Cloud Architect",
        "domain": "Cloud Computing & Architecture",
        "technology": "GCP",
        "relevancy_score": 0.98,
        "exam_format": "Proctored - Online or Kryterium Test Center",
        "target_role": "Principal Cloud Architect",
        "description": "Validates expertise in designing, developing, and managing scalable, secure GCP solutions.",
    },
    {
        "title": "AWS Certified Solutions Architect - Professional",
        "domain": "Cloud Computing",
        "technology": "AWS",
        "relevancy_score": 0.95,
        "exam_format": "Proctored - Online or Pearson VUE Center",
        "target_role": "Senior Cloud Solutions Architect",
        "description": "Demonstrates advanced technical skills in designing distributed systems on AWS.",
    },
    {
        "title": "Certified Information Systems Security Professional (CISSP)",
        "domain": "Cybersecurity & Governance",
        "technology": "Security Architecture",
        "relevancy_score": 0.92,
        "exam_format": "Proctored - Pearson VUE Center",
        "target_role": "Information Security Director / Lead Architect",
        "description": "Gold standard in cybersecurity leadership, architecture, and risk management.",
    },
    {
        "title": "Certified Kubernetes Administrator (CKA)",
        "domain": "DevOps & Container Orchestration",
        "technology": "Kubernetes",
        "relevancy_score": 0.90,
        "exam_format": "Hands-on Performance-based - Online Proctored",
        "target_role": "Senior DevOps / Infrastructure Engineer",
        "description": "Performance-based exam verifying Kubernetes installation, configuration, and troubleshooting.",
    },
]


def seed_firestore():
    print(f"Connecting to Firestore for project: {PROJECT_ID}...")
    db = firestore.Client(project=PROJECT_ID)

    for item in SEED_DATA:
        doc_id = (
            item["title"]
            .lower()
            .replace(" ", "-")
            .replace("/", "-")
            .replace("&", "and")
            .replace(":", "")
            .replace("(", "")
            .replace(")", "")
        )
        doc_ref = db.collection(COLLECTION_NAME).document(doc_id)
        data = {
            **item,
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        doc_ref.set(data, merge=True)
        print(f"✅ Seeded certification: {item['title']} (ID: {doc_id})")

    print("\n🎉 Firestore seeding completed successfully!")


if __name__ == "__main__":
    seed_firestore()

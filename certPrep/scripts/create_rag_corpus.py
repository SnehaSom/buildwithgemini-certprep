"""Script to create a serverless Vertex AI RAG Corpus and import pg49513.txt."""

import sys
from vertexai.preview import rag
from vertexai.preview.rag.utils import resources as rr
import vertexai

PROJECT_ID = "qwiklabs-gcp-03-bbdb25896c9c"
LOCATION = "us-central1"  # Serverless RAG mode is us-central1
GCS_PATH = "gs://certprep-assets-qwiklabs-gcp-03-bbdb25896c9c/rag/pg49513.txt"


def create_and_index_corpus():
    print(f"Initializing Vertex AI for project {PROJECT_ID} in {LOCATION}...")
    vertexai.init(project=PROJECT_ID, location=LOCATION)

    # 1. Set Serverless mode
    cfg = f"projects/{PROJECT_ID}/locations/{LOCATION}/ragEngineConfig"
    try:
        rag.update_rag_engine_config(
            rag_engine_config=rag.RagEngineConfig(
                name=cfg,
                rag_managed_db_config=rag.RagManagedDbConfig(mode=rr.Serverless()),
            )
        )
        print("✅ Updated ragEngineConfig to Serverless mode.")
    except Exception as e:
        print(f"Note/Warning on update_rag_engine_config: {e}")

    # 2. Create Corpus
    print("Creating serverless RAG corpus 'certprep-gutenberg-corpus'...")
    corpus = rag.create_corpus(
        display_name="certprep-gutenberg-corpus",
        embedding_model_config=rag.EmbeddingModelConfig(
            publisher_model="publishers/google/models/text-embedding-005"
        ),
    )
    print(f"🎉 Created Corpus: {corpus.name}")

    # 3. Import and Index
    print(f"Importing and indexing {GCS_PATH}...")
    resp = rag.import_files(
        corpus_name=corpus.name,
        paths=[GCS_PATH],
        transformation_config=rag.TransformationConfig(
            chunking_config=rag.ChunkingConfig(chunk_size=512, chunk_overlap=100)
        ),
    )
    print(f"✅ Successfully imported {resp.imported_rag_files_count} file(s)!")
    print(f"CORPUS_NAME={corpus.name}")


if __name__ == "__main__":
    create_and_index_corpus()

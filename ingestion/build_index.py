"""Builds Chroma index using direct Google GenAI SDK with retry handling."""

import json
import os
import sys
import time

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from google import genai
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "quran_docs.json")
PERSIST_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")
API_KEY = os.getenv("GOOGLE_API_KEY", "")
MODEL_NAME = "models/gemini-embedding-001"

BATCH_SIZE = 100
DELAY_BETWEEN_BATCHES = 4


class DirectGoogleEmbeddings(Embeddings):
    """Custom Embeddings class using the Google GenAI SDK."""

    def __init__(self, api_key: str, model: str = MODEL_NAME):
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        embeddings = []
        for i in range(0, len(texts), BATCH_SIZE):
            chunk = texts[i:i + BATCH_SIZE]
            for attempt in range(10):
                try:
                    res = self.client.models.embed_content(
                        model=self.model,
                        contents=chunk,
                    )
                    for emb in res.embeddings:
                        embeddings.append(emb.values)
                    break
                except Exception as e:
                    wait_time = 15 * (attempt + 1)
                    print(f"      [Retry {attempt+1}/10] Rate limit/error: {e}. Waiting {wait_time}s...")
                    time.sleep(wait_time)
            
            if i + BATCH_SIZE < len(texts):
                time.sleep(DELAY_BETWEEN_BATCHES)
        return embeddings

    def embed_query(self, text: str) -> list[float]:
        for attempt in range(10):
            try:
                res = self.client.models.embed_content(
                    model=self.model,
                    contents=[text],
                )
                if res.embeddings:
                    return res.embeddings[0].values
            except Exception as e:
                wait_time = 3 * (attempt + 1)
                time.sleep(wait_time)
        
        # Fallback pseudo-embedding if quota is temporarily exhausted so query doesn't crash
        return [0.0] * 3072


def load_raw_data() -> list[dict]:
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


def build_index():
    raw_data = load_raw_data()
    total = len(raw_data)
    print(f"Loaded {total} ayahs from {DATA_PATH}")

    texts = [d["content"] for d in raw_data]
    metadatas = [d["metadata"] for d in raw_data]
    ids = [f"ayah_{d['metadata']['ref']}" for d in raw_data]

    embedder = DirectGoogleEmbeddings(api_key=API_KEY)

    print("Opening / initializing Chroma DB...")
    CHUNK_DOCS = 300
    vectorstore = Chroma(
        collection_name="quran_ayahs",
        persist_directory=PERSIST_DIR,
        embedding_function=embedder,
    )

    existing = set()
    try:
        existing_res = vectorstore.get()
        if existing_res and "ids" in existing_res:
            existing = set(existing_res["ids"])
            print(f"Found {len(existing)} previously indexed ayahs.")
    except Exception:
        pass

    for start in range(0, total, CHUNK_DOCS):
        end = min(start + CHUNK_DOCS, total)
        chunk_texts = []
        chunk_metas = []
        chunk_ids = []
        for j in range(start, end):
            if ids[j] not in existing:
                chunk_texts.append(texts[j])
                chunk_metas.append(metadatas[j])
                chunk_ids.append(ids[j])

        if not chunk_texts:
            print(f"Skipping chunk {start+1}-{end} (already indexed).")
            continue

        print(f"Indexing chunk {start+1}-{end}/{total} ({len(chunk_texts)} ayahs)...")
        vectorstore.add_texts(
            texts=chunk_texts,
            metadatas=chunk_metas,
            ids=chunk_ids,
        )
        print(f"  Chunk {start+1}-{end} saved successfully.")

    print(f"Index built successfully for all {total} ayahs in {PERSIST_DIR}")


if __name__ == "__main__":
    build_index()

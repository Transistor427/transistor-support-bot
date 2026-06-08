from pathlib import Path

import chromadb
import ollama

from bot.config import CHROMA_PATH, EMBED_MODEL, OLLAMA_BASE_URL

CHUNK_SIZE = 700
CHUNK_OVERLAP = 120


def chunk_text(text: str, source: str, extra_meta: dict | None = None) -> list[dict]:
    text = " ".join(text.split())
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        piece = text[start:end].strip()
        if piece:
            meta = {"source": source}
            if extra_meta:
                meta.update(extra_meta)
            chunks.append({"text": piece, "metadata": meta})
        start = end - CHUNK_OVERLAP
    return chunks


def _embed_texts(texts: list[str]) -> list[list[float]]:
    embeddings = []
    for text in texts:
        result = ollama.embeddings(
            model=EMBED_MODEL,
            prompt=text,
            options={"base_url": OLLAMA_BASE_URL},
        )
        embeddings.append(result["embedding"])
    return embeddings


def index_documents(collection_name: str, documents: list[dict]) -> int:
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(collection_name)

    all_chunks: list[dict] = []
    for doc in documents:
        all_chunks.extend(
            chunk_text(
                text=doc["text"],
                source=doc["source"],
                extra_meta=doc.get("metadata"),
            )
        )

    if not all_chunks:
        return 0

    texts = [chunk["text"] for chunk in all_chunks]
    embeddings = _embed_texts(texts)
    ids = [f"{collection_name}_{i}" for i in range(len(all_chunks))]

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=[chunk["metadata"] for chunk in all_chunks],
    )
    return len(all_chunks)

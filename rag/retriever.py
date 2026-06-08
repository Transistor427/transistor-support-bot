from pathlib import Path

import chromadb
import ollama

from bot.config import (
    CHROMA_PATH,
    EMBED_MODEL,
    LLM_MODEL,
    OLLAMA_BASE_URL,
    RAG_TOP_K,
)
from rag.prompts import SYSTEM_PROMPT, build_user_prompt

COLLECTIONS = ("manuals", "wiki", "support_history")


def _get_client() -> chromadb.PersistentClient:
    Path(CHROMA_PATH).mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=CHROMA_PATH)


def _search_collection(collection_name: str, query: str, top_k: int = 3) -> list[dict]:
    client = _get_client()
    try:
        collection = client.get_collection(collection_name)
    except Exception:
        return []

    embedding = ollama.embeddings(
        model=EMBED_MODEL,
        prompt=query,
        options={"base_url": OLLAMA_BASE_URL},
    )["embedding"]

    results = collection.query(
        query_embeddings=[embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for doc, meta, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        similarity = max(0.0, 1.0 - distance)
        chunks.append(
            {
                "text": doc,
                "source": meta.get("source", collection_name),
                "similarity": similarity,
            }
        )
    return chunks


def retrieve_context(question: str) -> list[dict]:
    all_chunks: list[dict] = []
    for collection in COLLECTIONS:
        all_chunks.extend(_search_collection(collection, question, top_k=3))

    all_chunks.sort(key=lambda item: item["similarity"], reverse=True)
    return all_chunks[:RAG_TOP_K]


def ask_support(question: str) -> dict:
    chunks = retrieve_context(question)
    confidence = chunks[0]["similarity"] if chunks else 0.0

    if not chunks:
        return {
            "answer": "Передаю ваш вопрос специалисту.",
            "confidence": 0.0,
            "sources": [],
        }

    user_prompt = build_user_prompt(question, chunks)
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        options={"base_url": OLLAMA_BASE_URL},
    )

    sources = list({chunk["source"] for chunk in chunks})
    return {
        "answer": response["message"]["content"],
        "confidence": confidence,
        "sources": sources,
    }

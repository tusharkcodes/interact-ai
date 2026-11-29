"""Query embeddings for RAG retrieval.

Uses the same Ollama model as document upload.
"""

from __future__ import annotations

from app.services.document_processing.constants import QUERY_EMBED_PREFIX
from app.services.ollama_embeddings import embed_texts


def generate_embedding(text: str) -> list[float]:
    vectors = embed_texts([f"{QUERY_EMBED_PREFIX}{text}"])
    return vectors[0]

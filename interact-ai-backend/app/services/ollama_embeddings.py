"""Embeddings from a local Ollama model.

Used for both document chunks and chat retrieval queries so both sides
share one vector space.
"""

from __future__ import annotations

import requests

from app.core.config import settings
from app.services.document_processing.constants import EMBEDDING_MODEL_NAME


class OllamaEmbeddingError(RuntimeError):
    pass


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Return one embedding per input string, in the same order."""
    if not texts:
        return []

    try:
        response = requests.post(
            f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/embed",
            json={
                "model": EMBEDDING_MODEL_NAME,
                "input": texts,
            },
            timeout=settings.OLLAMA_EMBED_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise OllamaEmbeddingError(
            f"Ollama embedding request failed: {exc}"
        ) from exc

    embeddings = payload.get("embeddings")
    if not isinstance(embeddings, list) or len(embeddings) != len(texts):
        raise OllamaEmbeddingError(
            "Ollama returned an unexpected embeddings payload"
        )

    return embeddings

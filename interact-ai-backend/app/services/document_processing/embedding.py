"""Document chunk embeddings via the local Ollama model.

`generate_embeddings` keeps the same input and output shape the upload
pipeline already expects.
"""

from __future__ import annotations

from app.services.document_processing.constants import (
    DOCUMENT_EMBED_PREFIX,
    EMBEDDING_BATCH_SIZE,
)
from app.services.ollama_embeddings import embed_texts


def generate_embeddings(chunks: list[dict]) -> list[dict]:
    if not chunks:
        return []

    texts = [f"{DOCUMENT_EMBED_PREFIX}{chunk['text']}" for chunk in chunks]
    vectors: list[list[float]] = []

    for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
        batch = texts[start : start + EMBEDDING_BATCH_SIZE]
        vectors.extend(embed_texts(batch))

    return [
        {
            **chunk,
            "embedding": vector,
        }
        for chunk, vector in zip(chunks, vectors)
    ]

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
from app.services.document_processing.sparse_embeddings import (
    embed_sparse_documents,
)

#previous version
"""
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
"""

# new updated version in hybrid rag implementation

def generate_embeddings(chunks: list[dict]) -> list[dict]:
    if not chunks:
        return []

    texts = [f"{DOCUMENT_EMBED_PREFIX}{chunk['text']}" for chunk in chunks]
    dense_vectors: list[list[float]] = []

    for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
        batch = texts[start : start + EMBEDDING_BATCH_SIZE]
        dense_vectors.extend(embed_texts(batch))

    sparse_vectors = embed_sparse_documents([chunk["text"] for chunk in chunks])

    if len(dense_vectors) != len(chunks):
        raise RuntimeError("Dense embedding count does not match chunk count")

    if len(sparse_vectors) != len(chunks):
        raise RuntimeError("Sparse embedding count does not match chunk count")

    return [
        {
            **chunk,
            "embedding": dense_vector,
            "sparse_embedding": sparse_vector,
        }
        for chunk, dense_vector, sparse_vector in zip(
            chunks,
            dense_vectors,
            sparse_vectors,
        )
    ]


"""Local MiniLM embeddings (kept in FastAPI for now).

The model is loaded lazily on first embed so FastAPI startup stays fast.
"""

from __future__ import annotations

import threading
from typing import Any

from app.services.document_processing.constants import (
    EMBEDDING_BATCH_SIZE,
    EMBEDDING_MODEL_NAME,
)

_model = None
_model_lock = threading.Lock()


def get_model():
    """Load MiniLM once per process (thread-safe)."""
    global _model

    if _model is None:
        with _model_lock:
            if _model is None:
                # Import here so torch/sentence-transformers are not loaded at API startup.
                from sentence_transformers import SentenceTransformer

                _model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    return _model


def generate_embeddings(chunks: list[dict]) -> list[dict]:
    if not chunks:
        return []

    texts = [chunk["text"] for chunk in chunks]

    embeddings = get_model().encode(
        texts,
        batch_size=EMBEDDING_BATCH_SIZE,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return [
        {
            **chunk,
            "embedding": embedding.tolist(),
        }
        for chunk, embedding in zip(chunks, embeddings)
    ]


def __getattr__(name: str) -> Any:
    # Keeps `from ...embedding import model` working without eager load.
    if name == "model":
        return get_model()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

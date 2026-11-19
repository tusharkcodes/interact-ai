"""Compatibility re-export — implementation lives in services."""

from app.services.document_processing.embedding import (
    generate_embeddings,
    get_model,
)

__all__ = ["generate_embeddings", "get_model", "model"]


def __getattr__(name: str):
    if name == "model":
        return get_model()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

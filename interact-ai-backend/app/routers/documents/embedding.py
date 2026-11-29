"""Compatibility re-export — implementation lives in services."""

from app.services.document_processing.embedding import generate_embeddings

__all__ = ["generate_embeddings"]

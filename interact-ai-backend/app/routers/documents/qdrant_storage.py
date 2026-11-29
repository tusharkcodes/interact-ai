"""Compatibility re-export — implementation lives in services."""

from app.services.document_processing.qdrant_storage import (
    delete_document_vectors,
    store_embeddings,
)

__all__ = ["store_embeddings", "delete_document_vectors"]
"""Qdrant client helpers for RAG retrieval (no embedding model imports)."""

from app.core.config import settings
from app.core.qdrant_client import client as qdrant_client

COLLECTION_NAME = settings.QDRANT_COLLECTION

__all__ = ["qdrant_client", "COLLECTION_NAME"]

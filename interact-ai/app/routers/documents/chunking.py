"""Compatibility re-export — implementation lives in services."""

from app.services.document_processing.chunking import chunking

__all__ = ["chunking"]

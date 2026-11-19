"""Compatibility re-export — implementation lives in services."""

from app.services.document_processing.text_extraction import extract_text

__all__ = ["extract_text"]

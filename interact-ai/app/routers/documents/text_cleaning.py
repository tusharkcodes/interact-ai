"""Compatibility re-export — implementation lives in services."""

from app.services.document_processing.text_cleaning import (
    clean_extracted_data,
    clean_text,
)

__all__ = ["clean_text", "clean_extracted_data"]

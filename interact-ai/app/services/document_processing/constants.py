"""Shared constants for document upload and embedding."""

from __future__ import annotations

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

EXTENSION_MIME_TYPES = {
    ".pdf": "application/pdf",
    ".docx": (
        "application/vnd.openxmlformats-officedocument."
        "wordprocessingml.document"
    ),
    ".txt": "text/plain",
}

# Tuned for all-MiniLM-L6-v2 (~256 token context).
CHUNK_SIZE_CHARS = 700
CHUNK_OVERLAP_CHARS = 120

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSIONS = 384
EMBEDDING_BATCH_SIZE = 32

QDRANT_UPSERT_BATCH_SIZE = 100

DOCUMENT_STATUS_PENDING = "pending"
DOCUMENT_STATUS_PROCESSING = "processing"
DOCUMENT_STATUS_READY = "ready"
DOCUMENT_STATUS_FAILED = "failed"

KB_STATUS_ACTIVE = "active"

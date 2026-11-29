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

# Chunk size stays in the same range; nomic-embed-text-v2-moe handles
# these passages, and the task prefix is applied at embed time.
CHUNK_SIZE_CHARS = 700
CHUNK_OVERLAP_CHARS = 120

EMBEDDING_MODEL_NAME = "nomic-embed-text-v2-moe"
EMBEDDING_DIMENSIONS = 768
EMBEDDING_BATCH_SIZE = 32
DOCUMENT_EMBED_PREFIX = "search_document: "
QUERY_EMBED_PREFIX = "search_query: "

QDRANT_UPSERT_BATCH_SIZE = 100

DOCUMENT_STATUS_PENDING = "pending"
DOCUMENT_STATUS_PROCESSING = "processing"
DOCUMENT_STATUS_READY = "ready"
DOCUMENT_STATUS_FAILED = "failed"

KB_STATUS_ACTIVE = "active"

"""End-to-end knowledge-base document processing pipeline."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.store_agents.knowledge_base_document import KnowledgeBaseDocument
from app.services.document_processing.chunking import chunking
from app.services.document_processing.constants import (
    DOCUMENT_STATUS_FAILED,
    DOCUMENT_STATUS_PROCESSING,
    DOCUMENT_STATUS_READY,
)
from app.services.document_processing.embedding import generate_embeddings
from app.services.document_processing.qdrant_storage import (
    delete_document_vectors,
    store_embeddings,
)
from app.services.document_processing.text_cleaning import clean_extracted_data
from app.services.document_processing.text_extraction import extract_text

logger = logging.getLogger(__name__)


def process_document(db: Session, document_id: UUID) -> KnowledgeBaseDocument:
    document = (
        db.query(KnowledgeBaseDocument)
        .filter(KnowledgeBaseDocument.id == document_id)
        .first()
    )

    if document is None:
        raise ValueError(f"Document not found: {document_id}")

    if not document.storage_path:
        raise ValueError("Document has no storage_path")

    document.status = DOCUMENT_STATUS_PROCESSING
    document.error_message = None
    db.commit()
    db.refresh(document)

    try:
        # Replace any previous vectors for re-processing.
        delete_document_vectors(str(document.id))

        extracted = extract_text(document.storage_path)
        cleaned = clean_extracted_data(extracted)

        if not cleaned:
            raise ValueError("No usable text remaining after cleaning")

        chunks = chunking(
            cleaned,
            shop_id=document.shop_id,
            document_id=document.id,
            knowledge_base_id=document.knowledge_base_id,
        )

        if not chunks:
            raise ValueError("Chunking produced no chunks")

        embedded_chunks = generate_embeddings(chunks)
        stored_count = store_embeddings(embedded_chunks)

        document.status = DOCUMENT_STATUS_READY
        document.chunk_count = stored_count
        document.error_message = None
        document.processed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(document)

        logger.info(
            "Processed document %s (%s chunks)",
            document.id,
            stored_count,
        )
        return document

    except Exception as exc:
        logger.exception("Failed processing document %s", document.id)

        try:
            delete_document_vectors(str(document.id))
        except Exception:
            logger.exception(
                "Failed cleaning Qdrant vectors for document %s",
                document.id,
            )

        document.status = DOCUMENT_STATUS_FAILED
        document.error_message = str(exc)[:2000]
        document.chunk_count = None
        document.processed_at = None
        db.commit()
        db.refresh(document)
        raise


def process_document_by_id(document_id: UUID) -> UUID:
    """
    Thread-safe entrypoint for FastAPI run_in_threadpool.
    Opens a dedicated DB session so the request session is never shared.
    """
    db = SessionLocal()
    try:
        document = process_document(db, document_id)
        return document.id
    finally:
        db.close()

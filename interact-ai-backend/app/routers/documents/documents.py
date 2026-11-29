"""Knowledge-base document upload and status APIs."""

from __future__ import annotations

import logging
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.database import get_db
from app.core.shopify_auth import get_shop_from_id_token
from app.models.store_agents.knowledge_base import KnowledgeBase
from app.models.store_agents.knowledge_base_document import KnowledgeBaseDocument
from app.models.stores.stores import Stores
from app.services.document_processing.constants import (
    ALLOWED_EXTENSIONS,
    DOCUMENT_STATUS_PENDING,
    EXTENSION_MIME_TYPES,
    KB_STATUS_ACTIVE,
)
from app.services.document_processing.file_storage import (
    delete_storage_file,
    save_upload_bytes,
)
from app.services.document_processing.pipeline import process_document_by_id
from app.services.document_processing.qdrant_storage import delete_document_vectors

logger = logging.getLogger(__name__)

router = APIRouter()


def _validate_upload(file: UploadFile, content: bytes) -> tuple[str, str]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    extension = Path(file.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    if len(content) > settings.MAX_UPLOAD_BYTES:
        max_mb = settings.MAX_UPLOAD_BYTES / (1024 * 1024)
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {max_mb:.0f} MB",
        )

    mime_type = file.content_type or EXTENSION_MIME_TYPES.get(extension)
    return extension, mime_type


def _get_or_create_knowledge_base(
    db: Session,
    *,
    shop_id: str,
    name: str,
) -> KnowledgeBase:
    knowledge_base = (
        db.query(KnowledgeBase)
        .filter(
            KnowledgeBase.shop_id == shop_id,
            KnowledgeBase.name == name,
            KnowledgeBase.status == KB_STATUS_ACTIVE,
        )
        .first()
    )

    if knowledge_base:
        return knowledge_base

    knowledge_base = KnowledgeBase(
        shop_id=shop_id,
        name=name,
        status=KB_STATUS_ACTIVE,
    )
    db.add(knowledge_base)
    db.flush()
    return knowledge_base


def _serialize_document(document: KnowledgeBaseDocument) -> dict:
    return {
        "id": str(document.id),
        "knowledge_base_id": str(document.knowledge_base_id),
        "shop_id": document.shop_id,
        "name": document.name,
        "original_filename": document.original_filename,
        "file_extension": document.file_extension,
        "mime_type": document.mime_type,
        "file_size_bytes": document.file_size_bytes,
        "storage_path": document.storage_path,
        "status": document.status,
        "chunk_count": document.chunk_count,
        "error_message": document.error_message,
        "created_at": document.created_at.isoformat() if document.created_at else None,
        "updated_at": document.updated_at.isoformat() if document.updated_at else None,
        "processed_at": (
            document.processed_at.isoformat() if document.processed_at else None
        ),
    }


@router.post("/upload-data")
async def upload_kb_data(
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
    file: UploadFile = File(...),
    name: str = Form(...),
    section: str = Form("General"),
):
    """
    Upload a knowledge-base document, persist metadata + file,
    then process with local MiniLM and store vectors in Qdrant.
    """
    # takes KB and Document name as input
    kb_name = (name or "").strip()
    document_name = (section or "").strip() or Path(file.filename or "document").stem

    if not kb_name:
        raise HTTPException(status_code=400, detail="Knowledge base name is required")

    content = await file.read()
    # Validate upload (allowed extension, not empty, size limit) and return extension + mime_type.
    extension, mime_type = _validate_upload(file, content)

    document_id = uuid4()
    storage_path = None

    try:
        # return the knowledge base name 
        knowledge_base = _get_or_create_knowledge_base(
            db,
            shop_id=shop.shop_domain,
            name=kb_name,
        )

        # Build a shop-scoped path, write the upload bytes to disk, and return that path.
        saved_path = save_upload_bytes(
            shop_id=shop.shop_domain,
            document_id=document_id,
            original_filename=file.filename,
            content=content,
        )
        storage_path = str(saved_path)
        
        document = KnowledgeBaseDocument(
            id=document_id,
            knowledge_base_id=knowledge_base.id,
            shop_id=shop.shop_domain,
            name=document_name,
            original_filename=Path(file.filename).name,
            file_extension=extension,
            mime_type=mime_type,
            file_size_bytes=len(content),
            storage_path=storage_path,
            status=DOCUMENT_STATUS_PENDING,
        )
        db.add(document)
        db.commit()
        db.refresh(document)

    except HTTPException:
        delete_storage_file(storage_path)
        raise
    except Exception as exc:
        db.rollback()
        delete_storage_file(storage_path)
        logger.exception("Failed to persist uploaded document")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save document: {exc}",
        ) from exc
    finally:
        await file.close()

    try:
        # MiniLM stays in-process for now; move to a worker/microservice later.
        await run_in_threadpool(process_document_by_id, document.id)
    except Exception as exc:
        db.expire_all()
        document = (
            db.query(KnowledgeBaseDocument)
            .filter(KnowledgeBaseDocument.id == document_id)
            .first()
        )
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Document saved but processing failed",
                "document": _serialize_document(document) if document else None,
                "error": str(exc),
            },
        ) from exc

    db.expire_all()
    document = (
        db.query(KnowledgeBaseDocument)
        .filter(KnowledgeBaseDocument.id == document_id)
        .first()
    )
    knowledge_base = (
        db.query(KnowledgeBase)
        .filter(KnowledgeBase.id == document.knowledge_base_id)
        .first()
    )

    return {
        "message": "Knowledge base document processed successfully",
        "knowledge_base": {
            "id": str(knowledge_base.id),
            "name": knowledge_base.name,
            "status": knowledge_base.status,
        },
        "document": _serialize_document(document),
    }


@router.get("/knowledge-bases")
def list_knowledge_bases(
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    """List active knowledge bases for the authenticated shop (agent form options)."""
    knowledge_bases = (
        db.query(KnowledgeBase)
        .filter(
            KnowledgeBase.shop_id == shop.shop_domain,
            KnowledgeBase.status == KB_STATUS_ACTIVE,
        )
        .order_by(KnowledgeBase.created_at.desc())
        .all()
    )

    return {
        "knowledge_bases": [
            {
                "id": str(kb.id),
                "name": kb.name,
                "status": kb.status,
                "created_at": kb.created_at.isoformat() if kb.created_at else None,
            }
            for kb in knowledge_bases
        ]
    }


@router.get("/{document_id}")
def get_document_status(
    document_id: UUID,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    document = (
        db.query(KnowledgeBaseDocument)
        .filter(
            KnowledgeBaseDocument.id == document_id,
            KnowledgeBaseDocument.shop_id == shop.shop_domain,
        )
        .first()
    )

    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return {"document": _serialize_document(document)}


@router.get("")
def list_documents(
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    documents = (
        db.query(KnowledgeBaseDocument)
        .filter(KnowledgeBaseDocument.shop_id == shop.shop_domain)
        .order_by(KnowledgeBaseDocument.created_at.desc())
        .all()
    )
    return {"documents": [_serialize_document(doc) for doc in documents]}


@router.delete("/{document_id}")
def delete_document(
    document_id: UUID,
    shop: Stores = Depends(get_shop_from_id_token),
    db: Session = Depends(get_db),
):
    document = (
        db.query(KnowledgeBaseDocument)
        .filter(
            KnowledgeBaseDocument.id == document_id,
            KnowledgeBaseDocument.shop_id == shop.shop_domain,
        )
        .first()
    )

    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        delete_document_vectors(str(document.id))
    except Exception:
        logger.exception("Failed deleting Qdrant vectors for %s", document.id)

    delete_storage_file(document.storage_path)
    db.delete(document)
    db.commit()

    return {"message": "Document deleted", "id": str(document_id)}

import logging
import sys

from app.core.qdrant_client import create_collection
from app.core.database import SessionLocal
from app.models.store_agents.knowledge_base_document import KnowledgeBaseDocument
from app.services.document_processing.pipeline import process_document_by_id

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main() -> int:
    create_collection()

    with SessionLocal() as db:
        document_ids = [
            row[0]
            for row in (
                db.query(KnowledgeBaseDocument.id)
                .filter(KnowledgeBaseDocument.storage_path.isnot(None))
                .order_by(KnowledgeBaseDocument.id)
                .all()
            )
        ]

    failures = 0

    for document_id in document_ids:
        try:
            process_document_by_id(document_id)
        except Exception:
            failures += 1
            logger.exception("Failed to reindex document %s", document_id)

    logger.info(
        "Reindex complete: %s documents, %s failures",
        len(document_ids),
        failures,
    )

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
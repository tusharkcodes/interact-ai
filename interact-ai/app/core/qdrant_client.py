from qdrant_client import QdrantClient, models

from app.core.config import settings

# Must match sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSIONS = 384

COLLECTION_NAME = settings.QDRANT_COLLECTION
client = QdrantClient(url=settings.QDRANT_URL)

_PAYLOAD_INDEX_FIELDS = (
    ("shop_id", models.PayloadSchemaType.KEYWORD),
    ("knowledge_base_id", models.PayloadSchemaType.KEYWORD),
    ("document_id", models.PayloadSchemaType.KEYWORD),
)


def ensure_payload_indexes() -> None:
    for field_name, field_schema in _PAYLOAD_INDEX_FIELDS:
        try:
            client.create_payload_index(
                collection_name=COLLECTION_NAME,
                field_name=field_name,
                field_schema=field_schema,
            )
        except Exception:
            # Index may already exist.
            pass


def create_collection() -> None:
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=EMBEDDING_DIMENSIONS,
                distance=models.Distance.COSINE,
            ),
        )
        print("Qdrant collection created successfully")
    else:
        print("Qdrant collection already exists")

    ensure_payload_indexes()

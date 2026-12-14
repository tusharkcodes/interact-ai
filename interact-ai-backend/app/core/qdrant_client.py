from sys import version
from qdrant_client import QdrantClient, models

from app.core.config import settings
from app.services.document_processing.constants import EMBEDDING_DIMENSIONS

COLLECTION_NAME = settings.QDRANT_COLLECTION
client = QdrantClient(url=settings.QDRANT_URL, prefer_grpc=False)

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


def _collection_vector_size() -> int | None:
    info = client.get_collection(COLLECTION_NAME)
    vectors = info.config.params.vectors
    if isinstance(vectors, dict):
        named = next(iter(vectors.values()), None)
        if named is None:
            return None
        return named.size
    return vectors.size

# //previous version
"""
def create_collection() -> None:
    if client.collection_exists(COLLECTION_NAME):
        current_size = _collection_vector_size()
        if current_size != EMBEDDING_DIMENSIONS:
            # MiniLM collections are 384-d and cannot store Ollama vectors.
            client.delete_collection(COLLECTION_NAME)
            print(
                "Deleted Qdrant collection with vector size "
                f"{current_size}; recreating at {EMBEDDING_DIMENSIONS}"
            )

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
"""

# //Updated version in hybrid rag implementation
def create_collection() -> None:
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config={
                "dense": models.VectorParams(
                    size=EMBEDDING_DIMENSIONS,
                    distance=models.Distance.COSINE,
                )
            },
            sparse_vectors_config={
                "sparse": models.SparseVectorParams(
                    index=models.SparseIndexParams(on_disk=False),
                    modifier=models.Modifier.IDF,
                )
            },
        )

    info = client.get_collection(COLLECTION_NAME)
    vectors = info.config.params.vectors
    sparse_vectors = info.config.params.sparse_vectors

    if not isinstance(vectors, dict) or "dense" not in vectors:
        raise RuntimeError(
            f"Qdrant collection {COLLECTION_NAME!r} does not have "
            "the required named dense vector"
        )

    if not sparse_vectors or "sparse" not in sparse_vectors:
        raise RuntimeError(
            f"Qdrant collection {COLLECTION_NAME!r} does not have "
            "the required sparse vector"
        )

    ensure_payload_indexes()
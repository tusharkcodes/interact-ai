from qdrant_client import QdrantClient, models
import os

QDRANT_URL = os.getenv(
    "QDRANT_URL",
    "http://localhost:6333"
)

COLLECTION_NAME = "interact_knowledge_base"

client = QdrantClient(url=QDRANT_URL)


def create_collection():

    if client.collection_exists(COLLECTION_NAME):
        print("Qdrant collection already exists")
        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )

    print("Qdrant collection created successfully")
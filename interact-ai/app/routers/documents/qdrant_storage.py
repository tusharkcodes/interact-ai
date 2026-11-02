from qdrant_client import models
from app.core.qdrant_client import client, COLLECTION_NAME


def store_embeddings(embedded_chunks: list):

    if not embedded_chunks:
        return 0

    points = []

    for chunk in embedded_chunks:

        payload = {
            key: value
            for key, value in chunk.items()
            if key != "embedding"
        }

        points.append(
            models.PointStruct(
                id=chunk["chunk_id"],
                vector=chunk["embedding"],
                payload=payload
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    return len(points)
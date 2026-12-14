"""Persist and manage document chunk vectors in Qdrant."""

from __future__ import annotations

from qdrant_client import models

from app.core.qdrant_client import COLLECTION_NAME, client
from app.services.document_processing.constants import QDRANT_UPSERT_BATCH_SIZE


def store_embeddings(embedded_chunks: list[dict]) -> int:
    if not embedded_chunks:
        return 0

    points: list[models.PointStruct] = []

    for chunk in embedded_chunks:

        payload = {
            key: value
            for key, value in chunk.items()
            if key not in {"embedding", "sparse_embedding"} and value is not None
        }

        vectors = {
            "dense": chunk["embedding"],
        }

        sparse_embedding = chunk.get("sparse_embedding")
        if sparse_embedding is not None:
            vectors["sparse"] = models.SparseVector(
                indices=sparse_embedding["indices"],
                values=sparse_embedding["values"],
            )

        points.append(
            models.PointStruct(
                id=chunk["chunk_id"],
                vector=vectors,
                payload=payload,
            )
        )


        #below is the previous code
        """
        payload = {
            key: value
            for key, value in chunk.items()
            if key != "embedding" and value is not None
        }

        points.append(
            models.PointStruct(
                id=chunk["chunk_id"],
                vector=chunk["embedding"],
                payload=payload,
            )
        )
        """

    for start in range(0, len(points), QDRANT_UPSERT_BATCH_SIZE):
        batch = points[start : start + QDRANT_UPSERT_BATCH_SIZE]
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=batch,
            wait=True,
        )

    return len(points)


def delete_document_vectors(document_id: str) -> None:
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchValue(value=str(document_id)),
                    )
                ]
            )
        ),
        wait=True,
    )

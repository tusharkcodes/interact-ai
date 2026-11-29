from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
    MatchAny,
)

from app.rag.embeddings import generate_embedding
from app.rag.qdrant_client import (
    qdrant_client,
    COLLECTION_NAME,
)


# def retrieve_context(
#     query: str,
#     shop_id: int,
#     knowledge_base_ids: list[str],
#     limit: int = 5,
# ) -> list[dict]:

#     query_vector = generate_embedding(query)


#     conditions = [
#         FieldCondition(
#             key="tu-shark.myshopify.com",
#             match=MatchValue(value="tu-shark.myshopify.com"),
#         )
#     ]

#     if knowledge_base_ids:
#         conditions.append(
#             FieldCondition(
#                 key="knowledge_base_id",
#                 match=MatchAny(any=knowledge_base_ids),
#             )
#         )

#     results = qdrant_client.query_points(
#         collection_name=COLLECTION_NAME,
#         query=query_vector,
#         query_filter=Filter(must=conditions),
#         limit=limit,
#         with_payload=True,
#     ).points

#     print("Results: ------>", results)

#     return [
#         {
#             "content": point.payload.get("content", ""),
#             "score": point.score,
#             "document_id": point.payload.get("document_id"),
#             "knowledge_base_id": point.payload.get("knowledge_base_id"),
#         }
#         for point in results
#         if point.payload
#     ]


def retrieve_context(
    query: str,
    shop_id: str,
    knowledge_base_ids: list[str],
    limit: int = 5,
) -> list[dict]:

    query_vector = generate_embedding(query)

    conditions = [
        FieldCondition(
            key="shop_id",
            match=MatchValue(value=shop_id),
        )
    ]

    if knowledge_base_ids:
        conditions.append(
            FieldCondition(
                key="knowledge_base_id",
                match=MatchAny(any=knowledge_base_ids),
            )
        )

    results = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=Filter(must=conditions),
        limit=limit,
        with_payload=True,
        with_vectors=False,
    ).points

    # print(f"\nQuery: {query}")
    # print(f"Retrieved: {len(results)} chunks")

    retrieved_context = []

    for index, point in enumerate(results, 1):
        payload = point.payload or {}

        item = {
            "content": payload.get("text", ""),
            "score": point.score,
            "document_id": payload.get("document_id"),
            "knowledge_base_id": payload.get("knowledge_base_id"),
            "chunk_id": payload.get("chunk_id"),
            "page_number": payload.get("page_number"),
            "chunk_index": payload.get("chunk_index"),
        }

        # print(f"\n--- Result {index} ---")
        # print(f"Score: {item['score']:.4f}")
        # print(f"Document: {item['document_id']}")
        # print(f"Page: {item['page_number']}")
        # print(f"Content: {item['content']}")

        retrieved_context.append(item)

    return retrieved_context

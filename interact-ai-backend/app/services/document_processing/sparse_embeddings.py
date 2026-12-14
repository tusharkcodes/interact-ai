from functools import lru_cache

from fastembed import SparseTextEmbedding


@lru_cache(maxsize=1)
def _model() -> SparseTextEmbedding:
    return SparseTextEmbedding(model_name="Qdrant/bm25")


def _to_qdrant_sparse(vector) -> dict | None:
    indices = [int(index) for index in vector.indices]
    values = [float(value) for value in vector.values]

    if not indices:
        return None

    if len(indices) != len(values):
        raise RuntimeError("Sparse embedding indices and values do not match")

    return {"indices": indices, "values": values}


def embed_sparse_documents(texts: list[str]) -> list[dict | None]:
    if not texts:
        return []

    vectors = list(_model().embed(texts))

    if len(vectors) != len(texts):
        raise RuntimeError("Sparse embedding count does not match document count")

    return [_to_qdrant_sparse(vector) for vector in vectors]


def embed_sparse_query(text: str) -> dict | None:
    vectors = list(_model().query_embed(text))

    if not vectors:
        raise RuntimeError("FastEmbed returned no sparse embedding for the query")

    return _to_qdrant_sparse(vectors[0])
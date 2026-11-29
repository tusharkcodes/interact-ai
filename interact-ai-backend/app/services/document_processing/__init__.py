"""Document processing services (extract → clean → chunk → embed → Qdrant).

Import concrete modules directly, e.g.:
`from app.services.document_processing.pipeline import process_document_by_id`
Avoid eager imports here so FastAPI startup does not always load MiniLM
when only constants/Qdrant helpers are needed.
"""

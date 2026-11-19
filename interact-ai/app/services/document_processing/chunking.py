"""Sentence-aware character chunking tuned for MiniLM."""

from __future__ import annotations

import re
from uuid import UUID, uuid4

from app.services.document_processing.constants import (
    CHUNK_OVERLAP_CHARS,
    CHUNK_SIZE_CHARS,
)

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _split_sentences(text: str) -> list[str]:
    parts = [part.strip() for part in _SENTENCE_SPLIT.split(text) if part.strip()]
    return parts or ([text.strip()] if text.strip() else [])


def _window_chunks(
    text: str,
    *,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    if len(text) <= chunk_size:
        return [text]

    sentences = _split_sentences(text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        candidate = f"{current} {sentence}".strip() if current else sentence

        if len(candidate) <= chunk_size:
            current = candidate
            continue

        if current:
            chunks.append(current)

        if len(sentence) <= chunk_size:
            current = sentence
            continue

        # Hard-split oversized sentences.
        start = 0
        while start < len(sentence):
            end = start + chunk_size
            piece = sentence[start:end].strip()
            if piece:
                chunks.append(piece)
            if end >= len(sentence):
                break
            start = max(end - overlap, start + 1)

        current = ""

    if current:
        chunks.append(current)

    if overlap <= 0 or len(chunks) <= 1:
        return chunks

    # Re-apply overlap only for hard-split pieces already handled above.
    return chunks


def chunking(
    cleaned_data: list[dict],
    *,
    shop_id: str,
    document_id: UUID | str,
    knowledge_base_id: UUID | str,
    chunk_size: int = CHUNK_SIZE_CHARS,
    overlap: int = CHUNK_OVERLAP_CHARS,
) -> list[dict]:
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: list[dict] = []
    chunk_index = 0
    document_id_str = str(document_id)
    knowledge_base_id_str = str(knowledge_base_id)

    for unit in cleaned_data:
        text = (unit.get("content") or "").strip()
        if not text:
            continue

        for chunk_text in _window_chunks(
            text,
            chunk_size=chunk_size,
            overlap=overlap,
        ):
            chunks.append(
                {
                    "chunk_id": str(uuid4()),
                    "shop_id": shop_id,
                    "document_id": document_id_str,
                    "knowledge_base_id": knowledge_base_id_str,
                    "page_number": unit.get("page_number"),
                    "paragraph_number": unit.get("paragraph_number"),
                    "chunk_index": chunk_index,
                    "text": chunk_text,
                    "character_count": len(chunk_text),
                }
            )
            chunk_index += 1

    return chunks

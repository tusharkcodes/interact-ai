"""Shared types for RAG evaluation datasets and results."""

from __future__ import annotations

from typing import Any, Literal, TypedDict


class EvalCase(TypedDict, total=False):
    id: str
    query: str
    # Chunk IDs that should be retrieved (preferred when available).
    relevant_chunk_ids: list[str]
    # Fallback: a retrieved chunk is relevant if its text contains any of these.
    relevant_contains: list[str]
    # Facts the answer should cover (used by LLM judge + traditional answer checks).
    expected_answer_facts: list[str]
    # Optional reference answer for the judge.
    reference_answer: str
    # If true, the system should refuse / say it lacks info.
    expect_insufficient_info: bool
    tags: list[str]
    metadata: dict[str, Any]


class Dataset(TypedDict, total=False):
    name: str
    description: str
    shop_id: str
    knowledge_base_ids: list[str]
    top_k: int
    system_prompt: str
    cases: list[EvalCase]


class RetrievedChunk(TypedDict, total=False):
    content: str
    score: float
    document_id: str | None
    knowledge_base_id: str | None
    chunk_id: str | None
    page_number: int | None
    chunk_index: int | None


EvalMode = Literal["traditional", "llm_judge", "both"]

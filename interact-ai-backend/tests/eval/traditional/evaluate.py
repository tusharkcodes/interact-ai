"""Run traditional retrieval (+ optional answer fact) evaluation."""

from __future__ import annotations

from typing import Any, Callable

from tests.eval.common.types import Dataset, RetrievedChunk
from tests.eval.traditional.metrics import (
    average_precision,
    fact_coverage,
    f1_at_k,
    hit_at_k,
    is_chunk_relevant,
    mean,
    mrr,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)


RetrieveFn = Callable[[str, str, list[str], int], list[RetrievedChunk]]
GenerateFn = Callable[[str, str, list[RetrievedChunk]], str] | None


def _label_mode(case: dict[str, Any]) -> tuple[list[str] | None, list[str] | None, int]:
    """Prefer chunk-id labels when present so metrics stay in [0, 1]."""
    ids = [str(x) for x in (case.get("relevant_chunk_ids") or []) if x]
    if ids:
        return ids, None, len(set(ids))

    contains = [str(x) for x in (case.get("relevant_contains") or []) if x]
    # Approximate: each contains cue stands in for one relevant document unit.
    return None, contains, max(len(contains), 1) if contains else 0


def evaluate_traditional(
    dataset: Dataset,
    retrieve_fn: RetrieveFn,
    generate_fn: GenerateFn = None,
) -> dict[str, Any]:
    top_k = int(dataset.get("top_k") or 5)
    shop_id = str(dataset.get("shop_id") or "")
    kb_ids = [str(x) for x in (dataset.get("knowledge_base_ids") or [])]
    system_prompt = str(dataset.get("system_prompt") or "")

    case_rows: list[dict[str, Any]] = []
    precisions: list[float] = []
    recalls: list[float] = []
    f1s: list[float] = []
    hits: list[float] = []
    mrrs: list[float] = []
    ndcgs: list[float] = []
    maps: list[float] = []
    fact_scores: list[float] = []

    for case in dataset.get("cases") or []:
        query = str(case.get("query") or "").strip()
        if not query:
            continue

        retrieved = retrieve_fn(query, shop_id, kb_ids, top_k)
        relevant_ids, relevant_contains, total_rel = _label_mode(case)

        relevances = [
            is_chunk_relevant(
                chunk_text=str(chunk.get("content") or ""),
                chunk_id=chunk.get("chunk_id"),
                relevant_chunk_ids=relevant_ids,
                relevant_contains=relevant_contains,
            )
            for chunk in retrieved
        ]

        p = precision_at_k(relevances, top_k)
        r = min(1.0, recall_at_k(relevances, total_rel, top_k))
        f1 = f1_at_k(p, r)
        hit = hit_at_k(relevances, top_k)
        rr = mrr(relevances)
        ndcg = min(1.0, ndcg_at_k(relevances, total_rel, top_k))
        ap = min(1.0, average_precision(relevances, total_rel))

        precisions.append(p)
        recalls.append(r)
        f1s.append(f1)
        hits.append(hit)
        mrrs.append(rr)
        ndcgs.append(ndcg)
        maps.append(ap)

        row: dict[str, Any] = {
            "id": case.get("id"),
            "query": query,
            "retrieved_count": len(retrieved),
            "relevances": relevances,
            "precision_at_k": round(p, 4),
            "recall_at_k": round(r, 4),
            "f1_at_k": round(f1, 4),
            "hit_at_k": hit,
            "mrr": round(rr, 4),
            "ndcg_at_k": round(ndcg, 4),
            "average_precision": round(ap, 4),
            "retrieved": [
                {
                    "chunk_id": chunk.get("chunk_id"),
                    "score": chunk.get("score"),
                    "page_number": chunk.get("page_number"),
                    "chunk_index": chunk.get("chunk_index"),
                    "relevant": relevances[index],
                    "content_preview": (chunk.get("content") or "")[:180],
                }
                for index, chunk in enumerate(retrieved)
            ],
        }

        if generate_fn is not None:
            answer = generate_fn(query, system_prompt, retrieved)
            facts = case.get("expected_answer_facts") or []
            coverage = fact_coverage(answer, facts)
            fact_scores.append(coverage)
            row["answer"] = answer
            row["fact_coverage"] = round(coverage, 4)

            if case.get("expect_insufficient_info"):
                lowered = answer.lower()
                refused = any(
                    phrase in lowered
                    for phrase in (
                        "don't have enough",
                        "do not have enough",
                        "not enough information",
                        "insufficient",
                        "not available in the context",
                        "cannot find",
                    )
                )
                row["insufficient_info_ok"] = refused

        case_rows.append(row)

    summary = {
        "cases": len(case_rows),
        "top_k": top_k,
        "precision_at_k": round(mean(precisions), 4),
        "recall_at_k": round(mean(recalls), 4),
        "f1_at_k": round(mean(f1s), 4),
        "hit_at_k": round(mean(hits), 4),
        "mrr": round(mean(mrrs), 4),
        "ndcg_at_k": round(mean(ndcgs), 4),
        "map": round(mean(maps), 4),
    }
    if fact_scores:
        summary["fact_coverage"] = round(mean(fact_scores), 4)

    return {
        "mode": "traditional",
        "dataset": dataset.get("name"),
        "summary": summary,
        "cases": case_rows,
    }

"""Traditional information-retrieval and lightweight answer metrics."""

from __future__ import annotations

import math
import re
from typing import Iterable, Sequence


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def is_chunk_relevant(
    chunk_text: str,
    chunk_id: str | None,
    relevant_chunk_ids: Sequence[str] | None,
    relevant_contains: Sequence[str] | None,
) -> bool:
    if relevant_chunk_ids and chunk_id and chunk_id in set(relevant_chunk_ids):
        return True

    if relevant_contains:
        haystack = _normalize(chunk_text)
        return any(_normalize(needle) in haystack for needle in relevant_contains if needle)

    return False


def precision_at_k(relevances: Sequence[bool], k: int) -> float:
    if k <= 0:
        return 0.0
    top = list(relevances)[:k]
    if not top:
        return 0.0
    return sum(1 for hit in top if hit) / len(top)


def recall_at_k(relevances: Sequence[bool], total_relevant: int, k: int) -> float:
    if total_relevant <= 0 or k <= 0:
        return 0.0
    top = list(relevances)[:k]
    return sum(1 for hit in top if hit) / total_relevant


def f1_at_k(precision: float, recall: float) -> float:
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def hit_at_k(relevances: Sequence[bool], k: int) -> float:
    top = list(relevances)[:k]
    return 1.0 if any(top) else 0.0


def mrr(relevances: Sequence[bool]) -> float:
    for index, hit in enumerate(relevances, start=1):
        if hit:
            return 1.0 / index
    return 0.0


def dcg_at_k(relevances: Sequence[bool], k: int) -> float:
    score = 0.0
    for index, hit in enumerate(list(relevances)[:k], start=1):
        if hit:
            score += 1.0 / math.log2(index + 1)
    return score


def ndcg_at_k(relevances: Sequence[bool], total_relevant: int, k: int) -> float:
    actual = dcg_at_k(relevances, k)
    ideal_hits = [True] * min(max(total_relevant, 0), k)
    ideal = dcg_at_k(ideal_hits, k)
    if ideal == 0:
        return 0.0
    return actual / ideal


def average_precision(relevances: Sequence[bool], total_relevant: int) -> float:
    if total_relevant <= 0:
        return 0.0
    hits = 0
    summed = 0.0
    for index, hit in enumerate(relevances, start=1):
        if not hit:
            continue
        hits += 1
        summed += hits / index
    return summed / total_relevant


def fact_coverage(answer: str, expected_facts: Iterable[str]) -> float:
    facts = [fact for fact in expected_facts if fact]
    if not facts:
        return 0.0
    haystack = _normalize(answer)
    matched = sum(1 for fact in facts if _normalize(fact) in haystack)
    return matched / len(facts)


def mean(values: Sequence[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)

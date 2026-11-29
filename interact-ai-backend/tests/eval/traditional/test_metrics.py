"""Unit tests for traditional metrics (no Qdrant / LLM required)."""

from tests.eval.traditional.metrics import (
    average_precision,
    f1_at_k,
    hit_at_k,
    mrr,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)


def test_precision_recall_hit_mrr():
    relevances = [False, True, True, False, False]
    assert precision_at_k(relevances, 5) == 0.4
    assert recall_at_k(relevances, total_relevant=2, k=5) == 1.0
    assert hit_at_k(relevances, 5) == 1.0
    assert mrr(relevances) == 0.5
    assert f1_at_k(0.4, 1.0) > 0.5


def test_ndcg_and_ap_perfect_ranking():
    relevances = [True, True, False]
    assert ndcg_at_k(relevances, total_relevant=2, k=3) == 1.0
    assert average_precision(relevances, total_relevant=2) == 1.0

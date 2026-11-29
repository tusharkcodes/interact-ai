"""Run LLM-as-a-judge evaluation over generated RAG answers."""

from __future__ import annotations

from typing import Any, Callable

from tests.eval.common.types import Dataset, RetrievedChunk
from tests.eval.llm_judge.judge import judge_answer
from tests.eval.traditional.metrics import mean


RetrieveFn = Callable[[str, str, list[str], int], list[RetrievedChunk]]
GenerateFn = Callable[[str, str, list[RetrievedChunk]], str]


def evaluate_llm_judge(
    dataset: Dataset,
    retrieve_fn: RetrieveFn,
    generate_fn: GenerateFn,
    judge_llm_config: dict[str, Any],
) -> dict[str, Any]:
    top_k = int(dataset.get("top_k") or 5)
    shop_id = str(dataset.get("shop_id") or "")
    kb_ids = [str(x) for x in (dataset.get("knowledge_base_ids") or [])]
    system_prompt = str(dataset.get("system_prompt") or "")

    case_rows: list[dict[str, Any]] = []
    faithfulness: list[float] = []
    relevance: list[float] = []
    completeness: list[float] = []
    utilization: list[float] = []
    overall: list[float] = []
    grounded_flags: list[float] = []

    for case in dataset.get("cases") or []:
        query = str(case.get("query") or "").strip()
        if not query:
            continue

        retrieved = retrieve_fn(query, shop_id, kb_ids, top_k)
        context = "\n\n".join(
            str(chunk.get("content") or "") for chunk in retrieved if chunk.get("content")
        )
        answer = generate_fn(query, system_prompt, retrieved)
        judgment = judge_answer(
            llm_config=judge_llm_config,
            query=query,
            context=context,
            answer=answer,
            expected_facts=list(case.get("expected_answer_facts") or []),
            reference_answer=case.get("reference_answer"),
            expect_insufficient_info=bool(case.get("expect_insufficient_info")),
        )

        faithfulness.append(judgment["faithfulness"])
        relevance.append(judgment["relevance"])
        completeness.append(judgment["completeness"])
        utilization.append(judgment["context_utilization"])
        overall.append(judgment["overall"])
        grounded_flags.append(1.0 if judgment["grounded"] else 0.0)

        case_rows.append(
            {
                "id": case.get("id"),
                "query": query,
                "retrieved_count": len(retrieved),
                "answer": answer,
                "judgment": {
                    key: judgment[key]
                    for key in (
                        "faithfulness",
                        "relevance",
                        "completeness",
                        "context_utilization",
                        "overall",
                        "grounded",
                        "rationale",
                    )
                },
            }
        )

    summary = {
        "cases": len(case_rows),
        "top_k": top_k,
        "faithfulness": round(mean(faithfulness), 4),
        "relevance": round(mean(relevance), 4),
        "completeness": round(mean(completeness), 4),
        "context_utilization": round(mean(utilization), 4),
        "overall": round(mean(overall), 4),
        "grounded_rate": round(mean(grounded_flags), 4),
    }

    return {
        "mode": "llm_judge",
        "dataset": dataset.get("name"),
        "summary": summary,
        "cases": case_rows,
    }

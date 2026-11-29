"""CLI runner for reusable RAG evaluation.

Examples (from interact-ai-backend):

  python -m tests.eval.run_eval --dataset sports_shoes_rag --mode traditional
  python -m tests.eval.run_eval --dataset sports_shoes_rag --mode llm_judge
  python -m tests.eval.run_eval --dataset sports_shoes_rag --mode both

Add another case pack later under tests/eval/datasets/cases/<name>.json
and pass --dataset <name>.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

# Allow `python -m tests.eval.run_eval` from the backend root.
BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import settings
from app.rag.generation import generate_response
from app.rag.retrieval import retrieve_context
from tests.eval.common.io import load_dataset, write_report
from tests.eval.common.report import print_summary
from tests.eval.common.types import RetrievedChunk
from tests.eval.llm_judge.evaluate import evaluate_llm_judge
from tests.eval.traditional.evaluate import evaluate_traditional


def _retrieve(
    query: str,
    shop_id: str,
    knowledge_base_ids: list[str],
    limit: int,
) -> list[RetrievedChunk]:
    return retrieve_context(
        query=query,
        shop_id=shop_id,
        knowledge_base_ids=knowledge_base_ids,
        limit=limit,
    )


def _generate(query: str, system_prompt: str, chunks: list[RetrievedChunk]) -> str:
    context = "\n\n".join(
        str(chunk.get("content") or "") for chunk in chunks if chunk.get("content")
    )
    return generate_response(
        llm_config=_llm_config(),
        system_prompt=system_prompt,
        user_message=query,
        context=context,
    )


def _llm_config() -> dict[str, Any]:
    api_key = (settings.GROQ_API_KEY or "").strip()
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing in .env. Required for generation / LLM judge."
        )
    return {
        "api_key": api_key,
        "base_url": settings.GROQ_BASE_URL,
        "model": settings.DEFAULT_LLM_MODEL,
        "temperature": 0.2,
        "max_tokens": 800,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run RAG retrieval / answer evaluation")
    parser.add_argument(
        "--dataset",
        required=True,
        help="Dataset name or path (e.g. sports_shoes_rag)",
    )
    parser.add_argument(
        "--mode",
        choices=["traditional", "llm_judge", "both"],
        default="both",
        help="traditional metrics, LLM judge, or both",
    )
    parser.add_argument(
        "--skip-generation",
        action="store_true",
        help="For traditional mode, skip answer generation / fact coverage",
    )
    args = parser.parse_args(argv)

    dataset = load_dataset(args.dataset)
    reports: dict[str, Any] = {
        "dataset": dataset.get("name"),
        "shop_id": dataset.get("shop_id"),
        "knowledge_base_ids": dataset.get("knowledge_base_ids"),
    }

    if args.mode in {"traditional", "both"}:
        generate_fn = None if args.skip_generation else _generate
        traditional = evaluate_traditional(
            dataset=dataset,
            retrieve_fn=_retrieve,
            generate_fn=generate_fn,
        )
        reports["traditional"] = traditional
        print_summary(traditional)

    if args.mode in {"llm_judge", "both"}:
        judged = evaluate_llm_judge(
            dataset=dataset,
            retrieve_fn=_retrieve,
            generate_fn=_generate,
            judge_llm_config=_llm_config(),
        )
        reports["llm_judge"] = judged
        print_summary(judged)

    out = write_report(prefix=str(dataset.get("name") or "rag_eval"), payload=reports)
    print(f"\nWrote report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

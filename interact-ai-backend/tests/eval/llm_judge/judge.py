"""LLM-as-a-judge client using the same OpenAI-compatible stack as chat."""

from __future__ import annotations

import json
import re
from typing import Any

from openai import OpenAI

from tests.eval.llm_judge.prompts import JUDGE_SYSTEM_PROMPT, build_judge_user_prompt


def _extract_json(text: str) -> dict[str, Any]:
    raw = (text or "").strip()
    if not raw:
        raise ValueError("Judge returned an empty response")

    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
    if not match:
        raise ValueError(f"Judge response was not JSON: {raw[:300]}")
    data = json.loads(match.group(0))
    if not isinstance(data, dict):
        raise ValueError("Judge JSON was not an object")
    return data


def _clamp_score(value: Any, default: float = 1.0) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return default
    return max(1.0, min(5.0, score))


def judge_answer(
    *,
    llm_config: dict[str, Any],
    query: str,
    context: str,
    answer: str,
    expected_facts: list[str] | None = None,
    reference_answer: str | None = None,
    expect_insufficient_info: bool = False,
) -> dict[str, Any]:
    client = OpenAI(
        api_key=llm_config["api_key"],
        base_url=llm_config.get("base_url"),
    )

    response = client.chat.completions.create(
        model=llm_config["model"],
        temperature=0,
        max_tokens=llm_config.get("max_tokens", 800),
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": build_judge_user_prompt(
                    query=query,
                    context=context,
                    answer=answer,
                    expected_facts=expected_facts or [],
                    reference_answer=reference_answer,
                    expect_insufficient_info=expect_insufficient_info,
                ),
            },
        ],
    )

    content = response.choices[0].message.content or ""
    parsed = _extract_json(content)

    return {
        "faithfulness": _clamp_score(parsed.get("faithfulness")),
        "relevance": _clamp_score(parsed.get("relevance")),
        "completeness": _clamp_score(parsed.get("completeness")),
        "context_utilization": _clamp_score(parsed.get("context_utilization")),
        "overall": _clamp_score(parsed.get("overall")),
        "grounded": bool(parsed.get("grounded", False)),
        "rationale": str(parsed.get("rationale") or "").strip(),
        "raw": content,
    }

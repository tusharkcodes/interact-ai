"""Load evaluation datasets and write result reports."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from tests.eval.common.types import Dataset

DATASETS_DIR = Path(__file__).resolve().parents[1] / "datasets"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


def resolve_dataset_path(name_or_path: str) -> Path:
    path = Path(name_or_path)
    if path.exists():
        return path

    candidate = DATASETS_DIR / name_or_path
    if candidate.exists():
        return candidate

    candidate = DATASETS_DIR / f"{name_or_path}.json"
    if candidate.exists():
        return candidate

    # Also look under datasets/cases for future case packs.
    case_candidate = DATASETS_DIR / "cases" / f"{name_or_path}.json"
    if case_candidate.exists():
        return case_candidate

    raise FileNotFoundError(
        f"Dataset not found: {name_or_path}. "
        f"Put JSON under {DATASETS_DIR} or {DATASETS_DIR / 'cases'}."
    )


def load_dataset(name_or_path: str) -> Dataset:
    path = resolve_dataset_path(name_or_path)
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict) or "cases" not in data:
        raise ValueError(f"Invalid dataset format in {path}")

    data.setdefault("name", path.stem)
    data.setdefault("top_k", 5)
    data.setdefault("knowledge_base_ids", [])
    data.setdefault(
        "system_prompt",
        (
            "You are a helpful store assistant. Answer only from the provided "
            "context. If the context is insufficient, say you do not have "
            "enough information."
        ),
    )
    return data  # type: ignore[return-value]


def write_report(prefix: str, payload: dict[str, Any]) -> Path:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = RESULTS_DIR / f"{prefix}_{stamp}.json"
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
    return path

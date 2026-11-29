"""Pretty-print evaluation summaries."""

from __future__ import annotations

from typing import Any


def print_summary(report: dict[str, Any]) -> None:
    mode = report.get("mode")
    dataset = report.get("dataset")
    summary = report.get("summary") or {}

    print("\n" + "=" * 60)
    print(f"RAG Eval | mode={mode} | dataset={dataset}")
    print("=" * 60)
    for key, value in summary.items():
        print(f"  {key:22s} {value}")
    print("=" * 60)

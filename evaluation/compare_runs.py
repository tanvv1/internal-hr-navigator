"""Compare two evaluation runs.

Usage (from the repository root):
    python -m evaluation.compare_runs v1-baseline v2-refined
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

METRICS = [
    "groundedness_avg", "relevance_avg", "similarity_avg",
    "tool_selection_accuracy_pct", "latency_ms_avg", "latency_ms_p95",
    "tokens_avg", "tokens_total", "errors",
]


def load(tag: str) -> dict:
    path = Path(f"evaluation/results/summary_{tag}.json")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("Usage: python -m evaluation.compare_runs <before-tag> <after-tag>")

    before_tag, after_tag = sys.argv[1], sys.argv[2]
    before, after = load(before_tag), load(after_tag)

    print(f"{'metric':32}{before_tag:>16}{after_tag:>16}{'change':>12}")
    for metric in METRICS:
        a, b = before.get(metric), after.get(metric)
        both_numbers = isinstance(a, (int, float)) and isinstance(b, (int, float))
        change = round(b - a, 2) if both_numbers else "-"
        print(f"{metric:32}{a!s:>16}{b!s:>16}{change!s:>12}")


if __name__ == "__main__":
    main()

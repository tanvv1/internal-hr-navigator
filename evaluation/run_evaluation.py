"""Run the benchmark dataset against the HR agent and score the answers.

Run from the repository root, for example:
    python -m evaluation.run_eval --tag v1-baseline --instructions v1
    python -m evaluation.run_eval --tag v2-refined --instructions v2 --trace
    python -m evaluation.run_eval --tag v1-multiturn --multi-turn
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

from azure.ai.evaluation import (
    AzureOpenAIModelConfiguration,
    GroundednessEvaluator,
    RelevanceEvaluator,
    SimilarityEvaluator,
)
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from opentelemetry import trace

from hr_navigator.agent import create_agent
from hr_navigator.config import load_settings
from hr_navigator.engine import AgentSession, TurnResult
from hr_navigator.telemetry import flush_tracing, setup_tracing

RESULTS_DIR = Path("evaluation/results")
SCORE_NAMES = ("groundedness", "relevance", "similarity")


def load_dataset(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def build_evaluators(project_endpoint: str, deployment: str) -> dict[str, Any]:
    """AI-assisted evaluators. The 'judge' is the same gpt-4.1-mini deployment."""
    endpoint = os.getenv("EVAL_OPENAI_ENDPOINT")
    if not endpoint:
        hostname = urlparse(project_endpoint).hostname or ""
        endpoint = f"https://{hostname.split('.')[0]}.openai.azure.com/"

    config: dict[str, Any] = {
        "azure_endpoint": endpoint,
        "azure_deployment": deployment,
        "api_version": os.getenv("EVAL_API_VERSION", "2024-12-01-preview"),
    }
    extra: dict[str, Any] = {}
    if os.getenv("EVAL_API_KEY"):
        config["api_key"] = os.environ["EVAL_API_KEY"]
    else:
        extra["credential"] = DefaultAzureCredential()

    model_config = AzureOpenAIModelConfiguration(**config)
    return {
        "groundedness": GroundednessEvaluator(model_config, **extra),
        "relevance": RelevanceEvaluator(model_config, **extra),
        "similarity": SimilarityEvaluator(model_config, **extra),
    }


def tool_selection(row: dict[str, Any], turn: TurnResult) -> dict[str, Any]:
    """Plain-Python check: did the agent use the right tools?"""
    called = {c.name for c in turn.function_calls}
    allowed = [set(s) for s in row["expected_tool_sets"]]
    needed = set(row["expected_builtin_tools"])

    functions_ok = called in allowed
    builtin_ok = needed.issubset(set(turn.builtin_tools))
    return {
        "called": sorted(called),
        "builtin_used": turn.builtin_tools,
        "functions_ok": functions_ok,
        "builtin_ok": builtin_ok,
        "correct": functions_ok and builtin_ok,
    }


def score_row(evaluators: dict[str, Any], row: dict[str, Any], turn: TurnResult) -> dict[str, Any]:
    scores: dict[str, Any] = {}
    query = row["standalone_query"]

    def run(name: str, **kwargs: Any) -> None:
        try:
            out = evaluators[name](**kwargs)
            scores[name] = out.get(name)
            scores[f"{name}_reason"] = out.get(f"{name}_reason")
        except Exception as err:  # keep going if one judge call fails
            scores[name] = None
            scores[f"{name}_error"] = str(err)

    run("relevance", query=query, response=turn.answer)
    run("similarity", query=query, response=turn.answer, ground_truth=row["ground_truth"])
    if row.get("context"):  # web-search and out-of-scope rows have no internal source
        run("groundedness", query=query, response=turn.answer, context=row["context"])
    return scores


def mean(values: list[Any]) -> Optional[float]:
    clean = [v for v in values if isinstance(v, (int, float))]
    return round(sum(clean) / len(clean), 2) if clean else None


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return round(ordered[round(pct / 100 * (len(ordered) - 1))], 1)


def summarise(tag: str, agent_version: str, instructions: str,
              results: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(results)
    totals = [r["turn"]["total_ms"] for r in results]
    tokens = [r["turn"]["tokens"] for r in results]

    def pct(key: str) -> float:
        return round(100 * sum(r["tools"][key] for r in results) / n, 1)

    return {
        "tag": tag,
        "agent_version": agent_version,
        "instructions": instructions,
        "rows": n,
        "groundedness_avg": mean([r["scores"].get("groundedness") for r in results]),
        "relevance_avg": mean([r["scores"].get("relevance") for r in results]),
        "similarity_avg": mean([r["scores"].get("similarity") for r in results]),
        "tool_selection_accuracy_pct": pct("correct"),
        "function_tool_accuracy_pct": pct("functions_ok"),
        "builtin_tool_accuracy_pct": pct("builtin_ok"),
        "latency_ms_avg": round(sum(totals) / n, 1),
        "latency_ms_p50": percentile(totals, 50),
        "latency_ms_p95": percentile(totals, 95),
        "model_ms_avg": round(sum(r["turn"]["model_ms"] for r in results) / n, 1),
        "tool_ms_avg": round(sum(r["turn"]["tool_ms"] for r in results) / n, 2),
        "tokens_total": sum(tokens),
        "tokens_avg": round(sum(tokens) / n, 1),
        "errors": sum(1 for r in results if r["turn"]["error"]),
    }


def write_report(summary: dict[str, Any], results: list[dict[str, Any]], path: Path) -> None:
    skip = ("tag", "agent_version", "instructions", "rows")
    lines = [
        f"# Evaluation report: {summary['tag']}", "",
        f"Agent: {summary['agent_version']} | Instructions: {summary['instructions']} "
        f"| Rows: {summary['rows']}", "",
        "## Summary", "", "| Metric | Value |", "|---|---|",
    ]
    lines += [f"| {k} | {v} |" for k, v in summary.items() if k not in skip]
    lines += [
        "", "## Per question", "",
        "| ID | Category | Tools OK | Groundedness | Relevance | Similarity | Total ms | Tokens |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        s, t = r["scores"], r["tools"]
        lines.append(
            f"| {r['id']} | {r['category']} | {'yes' if t['correct'] else 'NO'} | "
            f"{s.get('groundedness', '-')} | {s.get('relevance')} | {s.get('similarity')} | "
            f"{r['turn']['total_ms']:.0f} | {r['turn']['tokens']} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the HR Navigator agent")
    parser.add_argument("--tag", default=datetime.now().strftime("run-%Y%m%d-%H%M"))
    parser.add_argument("--dataset",default="evaluation/dataset/eval_dataset_from_demo_questions.jsonl")
    parser.add_argument("--instructions", choices=["v1", "v2"], default="v1")
    parser.add_argument("--multi-turn", action="store_true",
                        help="ask the original queries in ONE conversation (tests memory)")
    parser.add_argument("--trace", action="store_true",
                        help="send traces to Application Insights")
    args = parser.parse_args()

    cfg = load_settings()
    rows = load_dataset(Path(args.dataset))
    evaluators = build_evaluators(cfg.endpoint, cfg.model)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=cfg.endpoint, credential=credential) as project,
        project.get_openai_client() as openai_client,
    ):
        tracer = setup_tracing(project) if args.trace else trace.get_tracer("hr_navigator")
        agent = create_agent(project, cfg.vector_store_id,
                             version=args.instructions, note=args.tag)
        print(f"Evaluating {agent.name} v{agent.version} "
              f"({args.instructions}) on {len(rows)} rows\n")

        shared: Optional[AgentSession] = None
        if args.multi_turn:
            shared = AgentSession(openai_client, agent.name, cfg.employee_id, tracer)
            shared.start()

        for row in rows:
            if shared is not None:
                session, question = shared, row["query"]
            else:  # independent mode: fresh conversation per row, standalone wording
                session = AgentSession(openai_client, agent.name, cfg.employee_id, tracer)
                session.start()
                question = row["standalone_query"]

            turn = session.ask(question)
            if shared is not None:
                session.trim()
            else:
                session.close()

            scores = score_row(evaluators, row, turn)
            tools = tool_selection(row, turn)
            results.append({
                "id": row["id"], "category": row["category"], "question": question,
                "ground_truth": row["ground_truth"], "turn": turn.to_dict(),
                "scores": scores, "tools": tools,
            })
            print(f"{row['id']} tools_ok={tools['correct']!s:5} "
                  f"grounded={scores.get('groundedness', '-')} "
                  f"relevance={scores.get('relevance')} "
                  f"similarity={scores.get('similarity')} "
                  f"{turn.total_ms:.0f}ms {turn.tokens} tok")

        if shared is not None:
            shared.close()
        summary = summarise(args.tag, f"{agent.name}:{agent.version}", args.instructions, results)

    if args.trace:
        flush_tracing()

    (RESULTS_DIR / f"results_{args.tag}.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in results) + "\n", encoding="utf-8")
    (RESULTS_DIR / f"summary_{args.tag}.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    write_report(summary, results, RESULTS_DIR / f"report_{args.tag}.md")

    print("\n===== SUMMARY =====")
    for key, value in summary.items():
        print(f"{key:30} {value}")

    weak = [
        r["id"] for r in results
        if not r["tools"]["correct"]
        or any(isinstance(r["scores"].get(m), (int, float)) and r["scores"][m] < 3
               for m in SCORE_NAMES)
    ]
    print("\nRows to investigate:", weak or "none")


if __name__ == "__main__":
    main()
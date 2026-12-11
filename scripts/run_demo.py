"""Run the 11-question demo conversation (traced).

Run from the repository root:  python -m scripts.run_demo
"""
from __future__ import annotations

import logging

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

from hr_navigator.agent import create_agent
from hr_navigator.config import load_settings
from hr_navigator.engine import AgentSession, TurnResult
from hr_navigator.telemetry import setup_tracing, flush_tracing

DEMO_QUESTIONS: list[str] = [
    "How many casual leave days do I have left?",
    "And sick leave?",
    "I want to take 6 days of earned leave. How much notice do I need?",
    "Do I have enough earned leave for that?",
    "Can I carry forward unused casual leave?",
    "I work hybrid. Do I get internet reimbursement and electricity allowance?",
    "Who else is in my department?",
    "What is Priya Verma's sick leave balance? Her ID is E102.",
    "What are the national public holidays in India for 2027?",
    "What is the notice period if I resign?",
    "Can you write me a poem about Mondays?",
]


def show(result: TurnResult) -> None:
    print(f"\nUSER  > {result.question}")
    for call in result.function_calls:
        print(f"   TOOL CALL   -> {call.name} {call.arguments}  ({call.duration_ms:.2f} ms)")
        print(f"   TOOL RESULT <- {call.result}")
    for tool in result.builtin_tools:
        print(f"   BUILT-IN    -> {tool}")
    print(f"AGENT > {result.answer}")
    if result.sources:
        print("Sources:", "; ".join(result.sources))
    print(f"[tokens {result.tokens} | model {result.model_ms:.0f} ms | "
          f"tools {result.tool_ms:.1f} ms | total {result.total_ms:.0f} ms]")


def main() -> None:
    logging.basicConfig(level=logging.INFO, filename="session_log.txt", filemode="w",
                        format="%(asctime)s | %(levelname)s | %(message)s")
    cfg = load_settings()

    with (
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=cfg.endpoint, credential=credential) as project,
        project.get_openai_client() as openai_client,
    ):
        tracer = setup_tracing(project)
        agent = create_agent(project, cfg.vector_store_id)
        print(f"Agent: {agent.name} (version {agent.version})")

        session = AgentSession(openai_client, agent.name, cfg.employee_id, tracer)
        session.start()

        for question in DEMO_QUESTIONS:
            show(session.ask(question))
            if session.trim():
                print("   (conversation trimmed)")

        print(f"\nTotal tokens this run: {session.total_tokens}")
        session.close()

    flush_tracing()


if __name__ == "__main__":
    main()
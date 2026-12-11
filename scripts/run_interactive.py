"""Run a clean interactive HR Navigator session.

Run from the repository root:
    python -m scripts.run_interactive
"""

from __future__ import annotations

import logging

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

from hr_navigator.agent import create_agent
from hr_navigator.config import load_settings
from hr_navigator.engine import AgentSession
from hr_navigator.telemetry import setup_tracing, flush_tracing


def configure_logging() -> None:
    """Reduce SDK noise so the conversation is easy to follow."""
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s:%(name)s:%(message)s",
    )

    for name in (
        "azure",
        "azure.core",
        "azure.identity",
        "httpx",
        "httpx2",
        "openai",
        "opentelemetry",
    ):
        logging.getLogger(name).setLevel(logging.WARNING)

    logging.getLogger("hr_navigator").setLevel(logging.WARNING)


def print_header(employee_id: str) -> None:
    print("\n" + "=" * 58)
    print("                 INTERNAL HR NAVIGATOR")
    print("              NORTHWIND TECHNOLOGIES")
    print("=" * 58)
    print(f"  Employee ID : {employee_id}")
    print("  Instructions: V2")
    print("-" * 58)
    print("  Ask about HR policies, leave and workplace information.")
    print("  Type 'exit' to end the session.")
    print("=" * 58 + "\n")


def print_response(result) -> None:
    print("\n" + "-" * 58)
    print("YOU")
    print(result.question)

    print("\nHR NAVIGATOR")
    print(result.answer)

    if result.function_calls:
        names = ", ".join(
            dict.fromkeys(call.name for call in result.function_calls)
        )
        print(f"\nTools used: {names}")

    if result.builtin_tools:
        print(f"Knowledge tools: {', '.join(result.builtin_tools)}")

    if result.sources:
        print("Sources:")
        for source in result.sources:
            print(f"  - {source}")

    if result.error:
        print(f"\nRequest status: {result.error}")

    print(
        f"\n[{result.tokens} tokens | "
        f"{result.total_ms / 1000:.1f}s]"
    )
    print("-" * 58)


def main() -> None:
    configure_logging()
    settings = load_settings()
    employee_id = settings.employee_id

    print_header(employee_id)

    session = None

    try:
        with (
            DefaultAzureCredential() as credential,
            AIProjectClient(
                endpoint=settings.endpoint,
                credential=credential,
            ) as project,
        ):
            tracer = setup_tracing(project)

            # Explicitly select V2 instructions.
            agent = create_agent(
                project,
                settings.vector_store_id,
                version="v2",
                note="interactive",
            )

            with project.get_openai_client() as openai_client:
                session = AgentSession(
                    openai_client,
                    agent.name,
                    employee_id,
                    tracer,
                )

                try:
                    session.start()

                    print(
                        f"Connected: {agent.name} "
                        f"(agent version {agent.version})"
                    )
                    print("Session ready. Ask your first question.\n")

                    while True:
                        try:
                            question = input("You > ").strip()
                        except EOFError:
                            print("\nInput closed. Ending session.")
                            break

                        if question.lower() in {"exit", "quit"}:
                            print("\nEnding your HR Navigator session.")
                            break

                        if not question:
                            continue

                        result = session.ask(question)
                        print_response(result)

                        if session.trim():
                            print(
                                "[Conversation history refreshed.]\n"
                            )

                finally:
                    session.close()

    except KeyboardInterrupt:
        print("\nSession interrupted. Goodbye.")

    finally:
        flush_tracing()


if __name__ == "__main__":
    main()
        
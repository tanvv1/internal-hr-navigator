
"""Send OpenTelemetry traces to the Application Insights linked to Foundry."""

from __future__ import annotations

import logging
import os
from typing import Any

from opentelemetry import trace

log = logging.getLogger("hr_navigator.telemetry")


def setup_tracing(project: Any) -> trace.Tracer:
    """Enable tracing. The application continues if tracing fails."""

    os.environ.setdefault(
        "AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING", "true"
    )
    os.environ.setdefault(
        "AZURE_TRACING_GEN_AI_CONTENT_RECORDING_ENABLED", "true"
    )

    try:
        from azure.ai.projects.telemetry import AIProjectInstrumentor
        from azure.monitor.opentelemetry import configure_azure_monitor

        connection_string = (
            project.telemetry.get_application_insights_connection_string()
        )
        configure_azure_monitor(connection_string=connection_string)
        AIProjectInstrumentor().instrument()

        log.info("Tracing enabled (Application Insights)")

    except Exception as err:
        log.warning("Tracing could not be enabled: %s", err)

    return trace.get_tracer("hr_navigator")


def flush_tracing() -> None:
    """Send buffered spans before the script exits."""

    flush = getattr(trace.get_tracer_provider(), "force_flush", None)

    if callable(flush):
        flush()

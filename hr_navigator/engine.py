"""Chat engine: one conversation with the HR agent (tools, memory, trimming, tracing)."""
from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

import openai as openai_lib
from opentelemetry import trace

from .data import USER_PROFILES
from .tools import TOOL_REGISTRY, set_current_user

log = logging.getLogger("hr_navigator.engine")

MAX_RETRIES = 3
MAX_TOOL_ROUNDS = 5
MAX_ITEMS = 12          # trim when the conversation holds more items than this
KEEP_LAST = 10          # ...and keep only this many recent messages
GEN_OPTIONS: dict[str, Any] = {"max_output_tokens": 600}   # set to {} if the service rejects it


@dataclass
class ToolCallRecord:
    name: str
    arguments: str
    result: str
    duration_ms: float


@dataclass
class TurnResult:
    """Everything we measured for one question."""
    question: str
    answer: str = ""
    function_calls: list[ToolCallRecord] = field(default_factory=list)
    builtin_tools: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    tokens: int = 0
    model_ms: float = 0.0    # time spent waiting for the model (includes file/web search)
    tool_ms: float = 0.0     # time spent running our own Python tools
    total_ms: float = 0.0    # whole question, start to finish
    error: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def call_with_retry(fn: Callable[..., Any], **kwargs: Any) -> Any:
    """Call the API and retry only for temporary problems."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return fn(**kwargs)
        except (openai_lib.RateLimitError, openai_lib.APIConnectionError,
                openai_lib.InternalServerError) as err:
            wait = 2 ** attempt
            log.warning("Temporary API error (%s). Retry %d/%d in %ds",
                        type(err).__name__, attempt, MAX_RETRIES, wait)
            if attempt == MAX_RETRIES:
                raise
            time.sleep(wait)
        except openai_lib.APIStatusError as err:
            log.error("API error %s: %s", err.status_code, err.message)
            raise


def run_tool(name: str, raw_args: str) -> str:
    """Run one of our Python tools safely. Always returns a JSON string."""
    func = TOOL_REGISTRY.get(name)
    if func is None:
        return json.dumps({
            "error": "unknown_tool",
            "message": f"There is no tool called {name}."
        })

    try:
        args = json.loads(raw_args) if raw_args else {}
    except json.JSONDecodeError:
        return json.dumps({
            "error": "bad_arguments",
            "message": "Arguments were not valid JSON."
        })

    try:
        return func(**args)
    except TypeError as err:
        log.warning("Invalid tool arguments: %s", err)
        return json.dumps({"error": "bad_arguments", "message": str(err)})
    except Exception as err:
        log.exception("Tool execution failed")
        return json.dumps({"error": "tool_failed", "message": str(err)})


def collect_sources(response: Any) -> list[str]:
    """Document and web citations attached to the answer."""
    found: set[str] = set()
    for item in response.output:
        if item.type != "message":
            continue
        for part in item.content:
            for ann in (getattr(part, "annotations", None) or []):
                if ann.type == "file_citation":
                    found.add("document: " + ann.filename)
                elif ann.type == "url_citation":
                    found.add("web: " + ann.url)
    return sorted(found)


def _message_text(item: Any) -> str:
    if isinstance(item.content, str):
        return item.content
    return "".join(getattr(part, "text", "") or "" for part in item.content)


class AgentSession:
    """One logged-in employee talking to the agent in one conversation."""

    def __init__(self, openai_client: Any, agent_name: str, employee_id: str,
                 tracer: Optional[trace.Tracer] = None) -> None:
        self.client = openai_client
        self.agent_ref = {"agent_reference": {"name": agent_name, "type": "agent_reference"}}
        self.employee_id = employee_id
        self.tracer = tracer or trace.get_tracer("hr_navigator")
        self.conv_id = ""
        self.profile_context = ""
        self.total_tokens = 0
        set_current_user(employee_id)

    def start(self) -> str:
        """Create the conversation and inject the employee profile as context."""
        p = USER_PROFILES[self.employee_id]
        self.profile_context = (
            f"[SESSION CONTEXT] The current user is {p['name']} "
            f"(Employee ID: {self.employee_id}), working as {p['role']} "
            f"in the {p['department']} department, based in {p['location']}. "
            f"Work model: {p['work_model']}. "
            f"HR administrator: {p['is_hr']}. "
            "Use this information to personalise answers."
        )
        conv = self.client.conversations.create(
            items=[{"type": "message", "role": "developer", "content": self.profile_context}]
        )
        self.conv_id = conv.id
        log.info("Conversation started: %s", conv.id)
        return conv.id

    def _model_call(self, payload: Any) -> tuple[Any, float, int]:
        started = time.perf_counter()
        with self.tracer.start_as_current_span("hr.model_call") as span:
            response = call_with_retry(
                self.client.responses.create,
                conversation=self.conv_id,
                input=payload,
                extra_body=self.agent_ref,
                **GEN_OPTIONS,
            )
            tokens = response.usage.total_tokens if response.usage else 0
            span.set_attribute("hr.tokens", tokens)
        return response, (time.perf_counter() - started) * 1000, tokens

    @staticmethod
    def _note_builtin(response: Any, result: TurnResult) -> None:
        names = {"file_search_call": "file_search", "web_search_call": "web_search"}
        for item in response.output:
            tool = names.get(item.type)
            if tool and tool not in result.builtin_tools:
                result.builtin_tools.append(tool)

    def _run_turn(self, question: str, result: TurnResult) -> None:
        response, ms, tokens = self._model_call(question)
        result.model_ms += ms
        result.tokens += tokens
        rounds = 0

        while True:
            self._note_builtin(response, result)
            calls = [i for i in response.output if i.type == "function_call"]
            if not calls:
                break

            rounds += 1
            if rounds > MAX_TOOL_ROUNDS:
                result.error = "too_many_tool_rounds"
                break

            outputs: list[dict[str, str]] = []
            for call in calls:
                started = time.perf_counter()
                with self.tracer.start_as_current_span(f"hr.tool.{call.name}") as tspan:
                    tspan.set_attribute("hr.tool.arguments", call.arguments)
                    output = run_tool(call.name, call.arguments)
                duration = (time.perf_counter() - started) * 1000

                result.function_calls.append(
                    ToolCallRecord(call.name, call.arguments, output, duration)
                )
                result.tool_ms += duration
                outputs.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": output,
                })

            response, ms, tokens = self._model_call(outputs)
            result.model_ms += ms
            result.tokens += tokens

        answer = (response.output_text or "").strip()
        result.answer = answer or "Sorry, I could not generate a response."
        result.sources = collect_sources(response)

    def ask(self, question: str) -> TurnResult:
        """Ask one question. Never raises: failures are stored in result.error."""
        result = TurnResult(question=question)
        started = time.perf_counter()

        with self.tracer.start_as_current_span("hr.question") as span:
            span.set_attribute("hr.employee_id", self.employee_id)
            try:
                self._run_turn(question, result)
            except Exception as err:
                log.exception("Question failed")
                result.error = f"{type(err).__name__}: {err}"
                result.answer = "Sorry, something went wrong. Please try again."
                span.record_exception(err)

            result.total_ms = (time.perf_counter() - started) * 1000
            span.set_attribute("hr.tokens", result.tokens)
            span.set_attribute("hr.model_ms", round(result.model_ms))
            span.set_attribute("hr.tool_ms", round(result.tool_ms))
            span.set_attribute("hr.tool_calls", len(result.function_calls))

        self.total_tokens += result.tokens
        log.info("Q: %s | tools=%s builtin=%s tokens=%d total_ms=%.0f",
                 question, [c.name for c in result.function_calls],
                 result.builtin_tools, result.tokens, result.total_ms)
        return result

    def trim(self) -> bool:
        """Keep the chat short: new conversation = profile note + last few messages."""
        items = list(self.client.conversations.items.list(self.conv_id, order="asc"))
        if len(items) <= MAX_ITEMS:
            return False

        recent = [i for i in items
                  if i.type == "message" and i.role in ("user", "assistant")][-KEEP_LAST:]

        seed: list[dict[str, str]] = [
            {"type": "message", "role": "developer", "content": self.profile_context}
        ]
        seed += [{"type": "message", "role": m.role, "content": _message_text(m)}
                 for m in recent]

        new_conv = self.client.conversations.create(items=seed)
        self.client.conversations.delete(conversation_id=self.conv_id)
        log.info("Trimmed %d items -> kept %d messages. New conversation %s",
                 len(items), len(recent), new_conv.id)
        self.conv_id = new_conv.id
        return True

    def close(self) -> None:
        try:
            self.client.conversations.delete(conversation_id=self.conv_id)
        except Exception as err:
            log.warning("Could not delete conversation: %s", err)
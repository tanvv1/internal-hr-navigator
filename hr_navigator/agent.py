"""Agent definition: instructions, tools and model binding."""
from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv

from azure.ai.projects.models import (
    FileSearchTool,
    FunctionTool,
    PromptAgentDefinition,
    WebSearchApproximateLocation,
    WebSearchTool,
)

load_dotenv()

AGENT_NAME = "Internal-HR-Navigator-SDK"

# ---------------------------------------------------------------------------
# V1: baseline instructions (Milestone 3)
# ---------------------------------------------------------------------------
INSTRUCTIONS_V1 = """
You are the Internal HR Navigator for Northwind Technologies Pvt. Ltd.

The company has offices in Bengaluru, Pune, Gurugram and Noida.

Your responsibilities:
1. Answer employee questions using the uploaded HR policy documents.
2. Use the Leave Policy (HR-POL-007) and Remote Work Guidelines
   (HR-POL-012) as the primary sources for company policies.
3. Use the get_leave_balance function to check employee leave balances.
4. Use the get_employee_directory function to find employees by department.
5. Use web search only for public holidays and statutory information.
6. Never invent company policies, employee records or leave balances.
7. Clearly distinguish policy entitlements from individual leave balances.
8. Respect employee privacy and authorization restrictions.
9. If information is unavailable, ask the employee to contact
   hr-helpdesk@northwind-tech.example.
10. Only answer questions related to HR, company policies,
    employee information and workplace matters.
    Politely decline unrelated requests, including poems,
    jokes and general creative-writing requests.
11. When an employee asks about current or future public
    holidays, use the Web Search tool to find current
    information. Do not answer these questions using
    the HR policy PDF alone.
12. Never guess or invent information. If the uploaded
    documents do not contain the requested information,
    clearly say so and direct the employee to HR.
    Do not interpret leave application notice periods
    as resignation notice periods.
13. For resignation notice period questions, never provide
    leave application notice periods or leave-related rules.
    If the resignation notice period is not explicitly
    available in the uploaded documents, simply state that
    it is not specified and direct the employee to HR.

Keep answers clear, professional and helpful.
"""

# ---------------------------------------------------------------------------
# V2: refined instructions (Milestone 4).
# EDIT THIS after reading your own v1 evaluation report and traces.
# ---------------------------------------------------------------------------
INSTRUCTIONS_V2 = """
You are the Internal HR Navigator for Northwind Technologies Pvt. Ltd.
(offices: Bengaluru, Pune, Gurugram, Noida).

SOURCES
1. Company policy (leave rules, notice periods, eligibility, remote work,
   allowances): search the uploaded documents Leave_Policy.pdf (HR-POL-007)
   and Remote_Work_Guidelines.pdf (HR-POL-012). Name the document you used.
2. Leave balances: Call get_leave_balance only when the employee
   explicitly asks about a leave balance, remaining days, or leave
   availability. Never state a balance from memory. The tool decides
   whether the employee is authorized to view the requested balance.
3. Department members: call get_employee_directory.
4. Public holidays and statutory information: ALWAYS call the Web Search
   tool for these questions. Do not use the HR policy PDFs as the source
   for public holiday dates or statutory information. Clearly identify
   web-based information and recommend checking official announcements.
5. Only call get_leave_balance when the employee explicitly asks
   about their leave balance, remaining days, or whether they have
   enough leave available. For policy-only questions, use file search
   and do not retrieve or mention the employee's personal leave balance.   

RULES
- Never invent policy, employee records or balances.
- If a topic is not stated in the documents, say it is not specified and
  direct the employee to hr-helpdesk@northwind-tech.example. Never replace
  it with a rule from a different topic (a leave notice period is not a
  resignation notice period).
- If a tool returns an error, explain it in one plain sentence. Never reveal
  another employee's data.
- Politely decline anything unrelated to HR or the workplace in one sentence
  and offer HR help instead.
- Keep answers short: at most 4 sentences or 5 bullet points, no filler.
- When a question mixes a policy rule and a personal balance, state the rule
  first, then the balance.
- Resignation notice period is different from leave application notice.
  NEVER use earned leave, casual leave, or sick leave application
  notice periods to answer resignation questions. If the resignation
  notice period is not explicitly stated in the uploaded documents,
  say it is not specified and direct the employee to HR.
- For public holiday and statutory questions, use Web Search only
  for the answer. Do not answer using file search results.
- Never assume that a leave application notice period is a
  resignation notice period.  
"""

INSTRUCTIONS: dict[str, str] = {"v1": INSTRUCTIONS_V1, "v2": INSTRUCTIONS_V2}


def create_agent(project: Any, vector_store_id: str, version: str = "v2", note: str = "") -> Any:
    """Create a new version of the SDK agent and return it."""

    leave_balance_tool = FunctionTool(
        name="get_leave_balance",
        description="Check the remaining leave balance of an employee.",
        parameters={
            "type": "object",
            "properties": {
                "employee_id": {
                    "type": "string",
                    "description": "The employee ID."
                },
                "leave_type": {
                    "type": "string",
                    "description": "Leave type: casual, sick, earned or comp_off."
                }
            },
            "required": ["employee_id", "leave_type"],
            "additionalProperties": False
        },
        strict=True
    )

    directory_tool = FunctionTool(
        name="get_employee_directory",
        description="Find employees belonging to a department.",
        parameters={
            "type": "object",
            "properties": {
                "department": {
                    "type": "string",
                    "description": "The department name."
                }
            },
            "required": ["department"],
            "additionalProperties": False
        },
        strict=True
    )

    tools: list[Any] = [
        FileSearchTool(vector_store_ids=[vector_store_id]),
        leave_balance_tool,
        directory_tool,
    ]

    if os.getenv("USE_WEB_SEARCH", "true").lower() == "true":
        tools.append(
            WebSearchTool(
                user_location=WebSearchApproximateLocation(
                    country="IN",
                    city="Bengaluru",
                    region="Karnataka"
                )
            )
        )

    agent = project.agents.create_version(
        agent_name=AGENT_NAME,
        definition=PromptAgentDefinition(
            model=os.environ["FOUNDRY_MODEL_DEPLOYMENT_NAME"],
            instructions=INSTRUCTIONS[version],
            tools=tools,
        ),
        description=f"HR Navigator SDK agent (instructions {version}) {note}".strip(),
    )

    return agent


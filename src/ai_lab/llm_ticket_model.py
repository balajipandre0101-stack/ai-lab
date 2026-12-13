from typing import Literal

import httpx
from pydantic import BaseModel, Field


class TicketPriority(BaseModel):
    priority: Literal["High", "Medium", "Low"] = Field(
        description="Predicted ticket priority"
    )
    reason: str = Field(description="Short explanation for the selected priority")


def build_zero_shot_prompt(ticket_text: str) -> str:
    return f"""
Classify the following IT support ticket into exactly one priority.

Priority definitions:
- High: Critical outage, security incident, or major business impact.
- Medium: Individual or department-level issue affecting work.
- Low: General request, information, or non-urgent assistance.

Ticket:
<ticket_context>
{ticket_text}
</ticket_context>

Return the priority and a short reason.
"""


def build_few_shot_prompt(ticket_text: str) -> str:
    return f"""
Classify the following IT support ticket.

Priority definitions:
- High: Critical outage, security incident, or major business impact.
- Medium: Individual or department-level issue affecting work.
- Low: General request, information, or non-urgent assistance.

Examples:

Ticket: Production server is down for all users
Priority: High

Ticket: One employee cannot access the office printer
Priority: Medium

Ticket: Request a software user guide
Priority: Low

Now classify this ticket:

<ticket_context>
{ticket_text}
</ticket_context>

Return the priority and a short reason.
"""


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2:3b"


def classify_ticket(
    ticket_text: str,
    strategy: str = "zero_shot",
) -> TicketPriority:
    if strategy == "zero_shot":
        prompt = build_zero_shot_prompt(ticket_text)
    elif strategy == "few_shot":
        prompt = build_few_shot_prompt(ticket_text)
    else:
        raise ValueError(f"Unsupported strategy: {strategy}")

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an IT support ticket priority classifier. "
                    "Return only structured data matching the schema."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "format": TicketPriority.model_json_schema(),
        "stream": False,
        "options": {"temperature": 0},
    }

    response = httpx.post(
        OLLAMA_URL,
        json=payload,
        timeout=120,
    )
    response.raise_for_status()

    raw_output = response.json()["message"]["content"]

    return TicketPriority.model_validate_json(raw_output)

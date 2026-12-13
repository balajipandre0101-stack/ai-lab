"""Day 14 - Activity 1: Build a basic agent loop."""

from typing import Any

TICKETS = {
    "1042": {"status": "In Progress", "issue": "Laptop not starting"},
    "1043": {"status": "Resolved", "issue": "VPN connectivity"},
}


def check_ticket(ticket_id: str) -> dict[str, str]:
    """Simulate an IT ticket lookup."""
    if ticket_id not in TICKETS:
        raise ValueError(f"Ticket {ticket_id} was not found.")
    return TICKETS[ticket_id]


TOOLS = {"check_ticket": check_ticket}


def call_model(messages: list[dict[str, Any]]) -> dict[str, Any]:
    """Simulate model decisions without requiring an API key."""
    observations = [m for m in messages if m["role"] == "tool"]

    if not observations:
        return {
            "thought": "I need to look up the ticket.",
            "tool_call": {
                "name": "check_ticket",
                "arguments": {"ticket_id": messages[0]["ticket_id"]},
            },
        }

    result = observations[-1]["content"]

    if "error" in result:
        return {"final": f"I could not complete the lookup: {result['error']}"}

    return {"final": f"Ticket status: {result['status']}. Issue: {result['issue']}."}


def run_agent(ticket_id: str, max_steps: int = 5) -> str:
    """Run the model-tool-observation loop with a step limit."""
    messages: list[dict[str, Any]] = [
        {
            "role": "user",
            "content": f"Check ticket {ticket_id}.",
            "ticket_id": ticket_id,
        }
    ]

    for step in range(1, max_steps + 1):
        print(f"\n--- Step {step} ---")
        response = call_model(messages)

        if "final" in response:
            print("Final:", response["final"])
            return response["final"]

        print("Thought:", response["thought"])
        action = response["tool_call"]
        print("Action:", action)

        try:
            result = TOOLS[action["name"]](**action["arguments"])
        except Exception as exc:
            result = {"error": str(exc)}

        print("Observation:", result)
        messages.append({"role": "tool", "content": result})

    print("Maximum steps reached.")
    return "Agent stopped: step limit reached."


if __name__ == "__main__":
    print("===== SUCCESS SCENARIO =====")
    run_agent("1042")

    print("\n===== ERROR SCENARIO =====")
    run_agent("9999")

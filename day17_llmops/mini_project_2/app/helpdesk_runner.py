"""Day 17 Mini-Project 2: Integrated helpdesk runner."""

import asyncio
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

AGENT_FILE = (
    ROOT / "day14_agent_development" / "04_helpdesk_agent" / "helpdesk_agent.py"
)

spec = importlib.util.spec_from_file_location(
    "day14_helpdesk_agent",
    AGENT_FILE,
)

if spec is None or spec.loader is None:
    raise ImportError(f"Could not load helpdesk agent: {AGENT_FILE}")

agent_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent_module)


async def run_helpdesk(
    tool_name: str,
    tool_input,
    approved: bool = False,
) -> str:
    """Run an existing helpdesk tool asynchronously."""

    return await agent_module.execute_with_timeout(
        tool_name,
        tool_input,
        approved,
    )


if __name__ == "__main__":
    print("DAY 17 - MINI-PROJECT 2: HELPDESK RUNNER")
    print("=" * 55)

    # Read-only ticket lookup.
    test_input = agent_module.CheckTicketInput(ticket_id="1042")

    print("Tool: check_ticket")
    print("Ticket ID: 1042")

    result = asyncio.run(run_helpdesk("check_ticket", test_input))

    print("\nAgent result:")
    print(result)
    print("\nHelpdesk runner test completed.")

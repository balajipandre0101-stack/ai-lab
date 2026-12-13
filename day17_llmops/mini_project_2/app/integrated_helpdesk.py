"""Day 17 Mini-Project 2: Integrated and traced helpdesk workflow."""

import asyncio
import os
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[3]
MCP_DIR = ROOT / "day15_mcp_memory_multiagent"
MCP_SERVER = MCP_DIR / "mcp_server.py"

load_dotenv(MCP_DIR / ".env", override=True)

# Import the existing Day 17 tracing setup.
sys.path.insert(0, str(ROOT / "day17_llmops" / "observability"))
from tracing_setup import tracer  # noqa: E402


async def run_integrated_helpdesk():
    """Run an authenticated MCP helpdesk request with tracing."""

    auth_token = os.getenv("DAY15_MCP_AUTH_TOKEN")

    if not auth_token:
        raise RuntimeError("MCP authentication token is missing.")

    server_parameters = StdioServerParameters(
        command=str(ROOT / ".venv" / "bin" / "python"),
        args=[str(MCP_SERVER)],
        env={
            **os.environ,
            "DAY15_MCP_AUTH_TOKEN": auth_token,
        },
        cwd=str(ROOT),
    )

    with tracer.start_as_current_span("helpdesk.request") as request_span:
        request_span.set_attribute("service.name", "day17-helpdesk")
        request_span.set_attribute("request.type", "account_lockout")

        async with AsyncExitStack() as stack:
            read, write = await stack.enter_async_context(
                stdio_client(server_parameters)
            )

            session = await stack.enter_async_context(ClientSession(read, write))

            await session.initialize()

            request_span.set_attribute("mcp.connection", "established")

            # Step 1: Retrieve relevant IT policy.
            with tracer.start_as_current_span("mcp.search_kb") as search_span:
                search_span.set_attribute("mcp.tool", "search_kb")

                search_result = await session.call_tool(
                    "search_kb",
                    arguments={
                        "query": "What should I do if my account is locked?",
                        "auth_token": auth_token,
                    },
                )

                if search_result.isError:
                    search_span.set_attribute("tool.status", "error")
                    raise RuntimeError("MCP knowledge-base search failed.")

                policy_text = "\n".join(
                    content.text
                    for content in search_result.content
                    if hasattr(content, "text")
                )

                search_span.set_attribute("tool.status", "success")

            # Step 2: Retrieve an existing support ticket.
            with tracer.start_as_current_span("mcp.get_ticket") as ticket_span:
                ticket_span.set_attribute("mcp.tool", "get_ticket")

                ticket_result = await session.call_tool(
                    "get_ticket",
                    arguments={
                        "ticket_id": "1042",
                        "auth_token": auth_token,
                    },
                )

                if ticket_result.isError:
                    ticket_span.set_attribute("tool.status", "error")
                    raise RuntimeError("MCP ticket retrieval failed.")

                ticket_text = "\n".join(
                    content.text
                    for content in ticket_result.content
                    if hasattr(content, "text")
                )

                ticket_span.set_attribute("tool.status", "success")

        request_span.set_attribute("request.status", "success")

        print("=" * 60)
        print("DAY 17 - INTEGRATED HELPDESK RESULT")
        print("=" * 60)

        print("\nKnowledge-base policy:")
        print(policy_text[:1500])

        print("\nExisting support ticket:")
        print(ticket_text)

        print("\nIntegrated helpdesk workflow completed successfully.")


if __name__ == "__main__":
    asyncio.run(run_integrated_helpdesk())

"""Day 17 Mini-Project 2: Secure Day 15 MCP client."""

import asyncio
import os
from contextlib import AsyncExitStack
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[3]
MCP_DIR = ROOT / "day15_mcp_memory_multiagent"
MCP_SERVER = MCP_DIR / "mcp_server.py"

load_dotenv(MCP_DIR / ".env", override=True)


async def test_mcp_tools():
    """Connect to MCP and test authenticated read-only tools."""

    auth_token = os.getenv("DAY15_MCP_AUTH_TOKEN")

    if not auth_token:
        raise RuntimeError("DAY15_MCP_AUTH_TOKEN is missing from the Day 15 .env file.")

    server_parameters = StdioServerParameters(
        command=str(ROOT / ".venv" / "bin" / "python"),
        args=[str(MCP_SERVER)],
        env={
            **os.environ,
            "DAY15_MCP_AUTH_TOKEN": auth_token,
        },
        cwd=str(ROOT),
    )

    async with AsyncExitStack() as stack:
        read, write = await stack.enter_async_context(stdio_client(server_parameters))

        session = await stack.enter_async_context(ClientSession(read, write))

        await session.initialize()

        print("MCP connection established.")

        tools_result = await session.list_tools()

        print("\nAvailable MCP tools:")
        for tool in tools_result.tools:
            print("-", tool.name)

        # Test 1: Authenticated ticket retrieval
        print("\nTesting authenticated ticket retrieval...")

        ticket_result = await session.call_tool(
            "get_ticket",
            arguments={
                "ticket_id": "1042",
                "auth_token": auth_token,
            },
        )

        print("\nTicket result:")
        for content in ticket_result.content:
            if hasattr(content, "text"):
                print(content.text)

        if ticket_result.isError:
            raise RuntimeError("MCP ticket retrieval failed.")

        print("\nAuthenticated ticket retrieval successful.")

        # Test 2: Authenticated knowledge-base search
        print("\nTesting authenticated knowledge-base search...")

        search_result = await session.call_tool(
            "search_kb",
            arguments={
                "query": "What should I do if my account is locked?",
                "auth_token": auth_token,
            },
        )

        print("\nKnowledge-base search result:")
        for content in search_result.content:
            if hasattr(content, "text"):
                print(content.text[:2000])

        if search_result.isError:
            raise RuntimeError("MCP knowledge-base search failed.")

        print("\nAuthenticated knowledge-base search successful.")
        print("\nMCP client tests completed.")


if __name__ == "__main__":
    asyncio.run(test_mcp_tools())

"""Day 15: Test the MCP server through an MCP client."""

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BASE_DIR = Path(__file__).resolve().parent
SERVER_FILE = BASE_DIR / "mcp_server.py"

load_dotenv(BASE_DIR / ".env")

AUTH_TOKEN = os.getenv("DAY15_MCP_AUTH_TOKEN")
APPROVAL_TOKEN = os.getenv("DAY15_APPROVAL_TOKEN")


async def print_result(result):
    for item in result.content:
        if item.type == "text":
            print(item.text)


async def main():
    if not AUTH_TOKEN or not APPROVAL_TOKEN:
        raise RuntimeError("MCP tokens are not configured.")

    server_params = StdioServerParameters(
        command=str(BASE_DIR.parent / ".venv" / "bin" / "python"),
        args=[str(SERVER_FILE)],
        env={
            **os.environ,
            "DAY15_MCP_AUTH_TOKEN": AUTH_TOKEN,
            "DAY15_APPROVAL_TOKEN": APPROVAL_TOKEN,
        },
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            print("\n=== MCP TOOL DISCOVERY ===")
            tools = await session.list_tools()
            for tool in tools.tools:
                print("-", tool.name)

            print("\n=== MCP RESOURCE DISCOVERY ===")
            resources = await session.list_resources()
            for resource in resources.resources:
                print("-", resource.uri)

            print("\n=== GET TICKET TEST ===")
            result = await session.call_tool(
                "get_ticket",
                {
                    "ticket_id": "1042",
                    "auth_token": AUTH_TOKEN,
                },
            )
            print("Successful:", not result.isError)
            await print_result(result)

            print("\n=== HYBRID KNOWLEDGE SEARCH TEST ===")
            search_result = await session.call_tool(
                "search_kb",
                {
                    "query": "How can I recover a locked account?",
                    "auth_token": AUTH_TOKEN,
                },
            )
            print("Successful:", not search_result.isError)
            await print_result(search_result)

            print("\n=== POLICY RESOURCE TEST ===")
            resource_result = await session.read_resource("policy://catalog")
            for item in resource_result.contents:
                if hasattr(item, "text"):
                    print(item.text[:1000])

            print("\n=== SECURITY TEST: INVALID AUTH TOKEN ===")
            invalid_auth = await session.call_tool(
                "get_ticket",
                {
                    "ticket_id": "1042",
                    "auth_token": "wrong-token",
                },
            )
            print("Rejected:", invalid_auth.isError)
            await print_result(invalid_auth)

            print("\n=== WRITE APPROVAL TEST: WITHOUT APPROVAL ===")
            no_approval = await session.call_tool(
                "create_ticket",
                {
                    "issue": "Day 15 approval test",
                    "category": "Hardware",
                    "auth_token": AUTH_TOKEN,
                    "approval_token": "wrong-approval-token",
                },
            )
            print("Rejected:", no_approval.isError)
            await print_result(no_approval)

            print("\n=== WRITE APPROVAL TEST: WITH APPROVAL ===")
            approved = await session.call_tool(
                "create_ticket",
                {
                    "issue": "Day 15 approved MCP test",
                    "category": "Hardware",
                    "auth_token": AUTH_TOKEN,
                    "approval_token": APPROVAL_TOKEN,
                },
            )
            print("Successful:", not approved.isError)
            await print_result(approved)


if __name__ == "__main__":
    asyncio.run(main())

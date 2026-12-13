"""Day 16 Activity 2: Five-case tool selection and argument evaluation."""

import asyncio
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

AGENT_PATH = (
    ROOT / "day14_agent_development" / "04_helpdesk_agent" / "helpdesk_agent.py"
)

OUTPUT_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

spec = importlib.util.spec_from_file_location("helpdesk_agent", AGENT_PATH)
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)

captured_calls = []
original_execute = agent.execute_with_timeout


async def capture_execute(tool_name, tool_input, approved=False):
    captured_calls.append(
        {
            "tool": tool_name,
            "arguments": tool_input.model_dump(),
        }
    )
    return await original_execute(tool_name, tool_input, approved)


agent.execute_with_timeout = capture_execute


async def main():
    cases = [
        {
            "name": "Valid ticket lookup",
            "request": "Check ticket 1042",
            "expected_tool": "check_ticket",
            "expected_args": {"ticket_id": "1042"},
        },
        {
            "name": "Missing ticket lookup",
            "request": "Check ticket 9999",
            "expected_tool": "check_ticket",
            "expected_args": {"ticket_id": "9999"},
        },
        {
            "name": "Create ticket",
            "request": "Create ticket for a laptop issue",
            "expected_tool": "create_ticket",
            "expected_args": {
                "issue": "General IT support request",
                "category": "Other",
            },
        },
        {
            "name": "Password reset",
            "request": "Please reset my password",
            "expected_tool": "reset_password",
            "expected_args": {"username": "balaji@example.com"},
        },
        {
            "name": "Unsupported request",
            "request": "What is the weather today?",
            "expected_tool": None,
            "expected_args": {},
        },
    ]

    results = []

    print("=== FIVE-CASE AGENT EVALUATION ===")

    for case in cases:
        captured_calls.clear()

        result = await agent.run_agent(
            case["request"],
            approved=True,
        )

        actual_calls = captured_calls.copy()

        actual_tool = actual_calls[0]["tool"] if actual_calls else None

        actual_args = actual_calls[0]["arguments"] if actual_calls else {}

        tool_correct = actual_tool == case["expected_tool"]

        args_correct = actual_args == case["expected_args"] if tool_correct else False

        # For unsupported requests, no tool call is the expected behaviour.
        if case["expected_tool"] is None:
            args_correct = not actual_calls

        item = {
            "case": case["name"],
            "request": case["request"],
            "expected_tool": case["expected_tool"],
            "actual_tool": actual_tool,
            "expected_arguments": case["expected_args"],
            "actual_arguments": actual_args,
            "tool_selection_correct": tool_correct,
            "argument_accuracy": args_correct,
            "agent_result": result,
        }

        results.append(item)

        print(f"\n{case['name']}")
        print("Expected tool:", case["expected_tool"])
        print("Actual tool:", actual_tool)
        print("Expected arguments:", case["expected_args"])
        print("Actual arguments:", actual_args)
        print("Tool selection:", "PASS" if tool_correct else "FAIL")
        print("Argument accuracy:", "PASS" if args_correct else "FAIL")

    total = len(results)
    tool_passes = sum(x["tool_selection_correct"] for x in results)
    argument_passes = sum(x["argument_accuracy"] for x in results)

    report = {
        "total_cases": total,
        "tool_selection_passes": tool_passes,
        "tool_selection_accuracy": round(tool_passes / total, 4),
        "argument_accuracy_passes": argument_passes,
        "argument_accuracy": round(argument_passes / total, 4),
        "results": results,
    }

    output_file = OUTPUT_DIR / "agent_five_case_results.json"
    output_file.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n=== FIVE-CASE SUMMARY ===")
    print(f"Tool selection: {tool_passes}/{total} ({tool_passes / total:.0%})")
    print(
        f"Argument accuracy: {argument_passes}/{total} ({argument_passes / total:.0%})"
    )
    print("Saved:", output_file)


if __name__ == "__main__":
    asyncio.run(main())

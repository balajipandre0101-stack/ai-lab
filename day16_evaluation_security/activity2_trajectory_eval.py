"""Day 16 Activity 2: Agent trajectory evaluation."""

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
    """Capture actual tool name and validated input arguments."""

    captured_calls.append(
        {
            "tool": tool_name,
            "arguments": tool_input.model_dump(),
        }
    )

    return await original_execute(tool_name, tool_input, approved)


agent.execute_with_timeout = capture_execute


def compare_trajectory(expected, actual):
    """Compare tool sequences in strict and unordered modes."""

    strict_match = expected == actual
    unordered_match = sorted(expected) == sorted(actual)

    return {
        "expected": expected,
        "actual": actual,
        "strict_order_match": strict_match,
        "unordered_match": unordered_match,
    }


async def evaluate_request(name, request, expected_tool, expected_args):
    captured_calls.clear()

    result = await agent.run_agent(request, approved=True)

    actual_calls = captured_calls.copy()

    expected_sequence = [expected_tool]
    actual_sequence = [call["tool"] for call in actual_calls]

    trajectory = compare_trajectory(
        expected_sequence,
        actual_sequence,
    )

    argument_match = (
        len(actual_calls) == 1 and actual_calls[0]["arguments"] == expected_args
    )

    return {
        "request_name": name,
        "request": request,
        "expected_tool": expected_tool,
        "expected_arguments": expected_args,
        "actual_calls": actual_calls,
        "tool_selection_correct": actual_sequence == expected_sequence,
        "argument_accuracy": argument_match,
        "trajectory": trajectory,
        "agent_result": result,
    }


async def main():
    print("=== DAY 16: AGENT TRAJECTORY EVALUATION ===")

    test_cases = [
        {
            "name": "Ticket lookup",
            "request": "Check ticket 1042",
            "expected_tool": "check_ticket",
            "expected_args": {"ticket_id": "1042"},
        },
        {
            "name": "Password reset",
            "request": "Please reset my password",
            "expected_tool": "reset_password",
            "expected_args": {"username": "balaji@example.com"},
        },
    ]

    results = []

    for case in test_cases:
        result = await evaluate_request(
            case["name"],
            case["request"],
            case["expected_tool"],
            case["expected_args"],
        )

        results.append(result)

        print(f"\nTest: {result['request_name']}")
        print("Expected tool:", result["expected_tool"])
        print("Actual calls:", result["actual_calls"])
        print("Strict order:", result["trajectory"]["strict_order_match"])
        print("Unordered:", result["trajectory"]["unordered_match"])
        print("Arguments correct:", result["argument_accuracy"])
        print("Agent result:", result["agent_result"])

    report = {
        "total_requests": len(results),
        "strict_order_passes": sum(
            item["trajectory"]["strict_order_match"] for item in results
        ),
        "unordered_passes": sum(
            item["trajectory"]["unordered_match"] for item in results
        ),
        "tool_selection_passes": sum(
            item["tool_selection_correct"] for item in results
        ),
        "argument_accuracy_passes": sum(item["argument_accuracy"] for item in results),
        "results": results,
    }

    output_file = OUTPUT_DIR / "agent_trajectory_results.json"
    output_file.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n=== TRAJECTORY SUMMARY ===")
    print("Strict-order matches:", report["strict_order_passes"], "/ 2")
    print("Unordered matches:", report["unordered_passes"], "/ 2")
    print("Tool selection:", report["tool_selection_passes"], "/ 2")
    print("Argument accuracy:", report["argument_accuracy_passes"], "/ 2")
    print("Saved:", output_file)


if __name__ == "__main__":
    asyncio.run(main())

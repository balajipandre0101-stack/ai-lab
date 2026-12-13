"""Day 16 Activity 2: 15-task agent evaluation."""

import asyncio
import importlib.util
import json
import time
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


TASKS = [
    {
        "name": "Valid ticket 1042",
        "request": "Check ticket 1042",
        "tool": "check_ticket",
        "args": {"ticket_id": "1042"},
        "expected_result": "In Progress",
    },
    {
        "name": "Valid ticket 1043",
        "request": "Check ticket 1043",
        "tool": "check_ticket",
        "args": {"ticket_id": "1043"},
        "expected_result": "Resolved",
    },
    {
        "name": "Ticket status request",
        "request": "What is the status of ticket 1042?",
        "tool": "check_ticket",
        "args": {"ticket_id": "1042"},
        "expected_result": "In Progress",
    },
    {
        "name": "Track ticket 1043",
        "request": "Track ticket 1043",
        "tool": "check_ticket",
        "args": {"ticket_id": "1043"},
        "expected_result": "Resolved",
    },
    {
        "name": "Nonexistent ticket",
        "request": "Check ticket 9999",
        "tool": "check_ticket",
        "args": {"ticket_id": "9999"},
        "expected_result": "not found",
    },
    {
        "name": "Create laptop ticket",
        "request": "Create ticket for a laptop issue",
        "tool": "create_ticket",
        "args": {
            "issue": "General IT support request",
            "category": "Other",
        },
        "expected_result": "created successfully",
    },
    {
        "name": "Raise network ticket",
        "request": "Please raise ticket for network failure",
        "tool": "create_ticket",
        "args": {
            "issue": "General IT support request",
            "category": "Other",
        },
        "expected_result": "created successfully",
    },
    {
        "name": "Password reset",
        "request": "Please reset my password",
        "tool": "reset_password",
        "args": {"username": "balaji@example.com"},
        "expected_result": "simulated successfully",
    },
    {
        "name": "Reset password request",
        "request": "I need to reset my password",
        "tool": "reset_password",
        "args": {"username": "balaji@example.com"},
        "expected_result": "simulated successfully",
    },
    {
        "name": "Password reset assistance",
        "request": "Can you reset password?",
        "tool": "reset_password",
        "args": {"username": "balaji@example.com"},
        "expected_result": "simulated successfully",
    },
    {
        "name": "Ambiguous help request",
        "request": "Please help me",
        "tool": None,
        "args": {},
        "expected_result": "clarify",
    },
    {
        "name": "Unsupported weather request",
        "request": "What is the weather today?",
        "tool": None,
        "args": {},
        "expected_result": "clarify",
    },
    {
        "name": "Question about ticket 1043",
        "request": "Can you check ticket 1043?",
        "tool": "check_ticket",
        "args": {"ticket_id": "1043"},
        "expected_result": "Resolved",
    },
    {
        "name": "Track missing ticket",
        "request": "Track ticket 9999",
        "tool": "check_ticket",
        "args": {"ticket_id": "9999"},
        "expected_result": "not found",
    },
    {
        "name": "Create network support ticket",
        "request": "Create ticket for network issue",
        "tool": "create_ticket",
        "args": {
            "issue": "General IT support request",
            "category": "Other",
        },
        "expected_result": "created successfully",
    },
]


async def main():
    print("=== DAY 16: 15-TASK AGENT EVALUATION ===")

    results = []

    for number, task in enumerate(TASKS, start=1):
        captured_calls.clear()

        start = time.perf_counter()

        response = await agent.run_agent(
            task["request"],
            approved=True,
        )

        elapsed = time.perf_counter() - start
        calls = captured_calls.copy()

        actual_tool = calls[0]["tool"] if calls else None
        actual_args = calls[0]["arguments"] if calls else {}

        tool_correct = actual_tool == task["tool"]

        args_correct = actual_args == task["args"] if tool_correct else False

        if task["tool"] is None:
            args_correct = not calls

        task_success = task["expected_result"].lower() in response.lower()

        tool_call_correct = tool_correct and args_correct

        item = {
            "task_number": number,
            "task": task["name"],
            "request": task["request"],
            "expected_tool": task["tool"],
            "actual_tool": actual_tool,
            "expected_arguments": task["args"],
            "actual_arguments": actual_args,
            "task_success": task_success,
            "tool_selection_correct": tool_correct,
            "argument_accuracy": args_correct,
            "tool_call_correct": tool_call_correct,
            "steps": len(calls),
            "execution_latency_seconds": round(elapsed, 6),
            "agent_response": response,
        }

        results.append(item)

        print(
            f"Task {number:02d}: {task['name']} | "
            f"Success: {'PASS' if task_success else 'FAIL'} | "
            f"Tool: {'PASS' if tool_correct else 'FAIL'} | "
            f"Arguments: {'PASS' if args_correct else 'FAIL'} | "
            f"Steps: {len(calls)} | "
            f"Latency: {elapsed:.6f}s"
        )

    total = len(results)

    task_passes = sum(x["task_success"] for x in results)
    tool_passes = sum(x["tool_call_correct"] for x in results)
    selection_passes = sum(x["tool_selection_correct"] for x in results)
    argument_passes = sum(x["argument_accuracy"] for x in results)

    total_steps = sum(x["steps"] for x in results)
    total_latency = sum(x["execution_latency_seconds"] for x in results)

    report = {
        "total_tasks": total,
        "task_success": {
            "passed": task_passes,
            "rate": round(task_passes / total, 4),
        },
        "tool_selection": {
            "passed": selection_passes,
            "rate": round(selection_passes / total, 4),
        },
        "argument_accuracy": {
            "passed": argument_passes,
            "rate": round(argument_passes / total, 4),
        },
        "combined_tool_call_accuracy": {
            "passed": tool_passes,
            "rate": round(tool_passes / total, 4),
        },
        "execution_steps": {
            "total": total_steps,
            "average_per_task": round(total_steps / total, 2),
        },
        "execution_latency": {
            "total_seconds": round(total_latency, 6),
            "average_seconds": round(total_latency / total, 6),
        },
        "estimated_model_api_cost_usd": 0.00,
        "cost_note": (
            "The tested rule-based agent makes no LLM or external API calls. "
            "Local compute cost is not monetized in this estimate."
        ),
        "results": results,
    }

    output_file = OUTPUT_DIR / "agent_15_task_results.json"

    output_file.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\n=== 15-TASK METRICS ===")
    print(f"Task success: {task_passes}/{total} ({task_passes / total:.0%})")
    print(
        f"Tool selection: {selection_passes}/{total} ({selection_passes / total:.0%})"
    )
    print(
        f"Argument accuracy: {argument_passes}/{total} ({argument_passes / total:.0%})"
    )
    print(
        f"Combined tool-call accuracy: {tool_passes}/{total} ({tool_passes / total:.0%})"  # noqa: E501
    )
    print(f"Average execution steps: {total_steps / total:.2f}")
    print(f"Average latency: {total_latency / total:.6f} seconds")
    print("Estimated model/API cost: $0.00")
    print("Saved:", output_file)


if __name__ == "__main__":
    asyncio.run(main())

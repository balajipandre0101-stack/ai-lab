"""Day 16 Activity 2: Detect regressions against the saved baseline."""

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"

BASELINE_FILE = DATA_DIR / "agent_15_task_baseline.json"
CURRENT_FILE = DATA_DIR / "agent_15_task_results.json"


def load_report(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def main():
    if not BASELINE_FILE.exists():
        raise FileNotFoundError(
            "Baseline not found. Save the initial evaluation as "
            "agent_15_task_baseline.json first."
        )

    if not CURRENT_FILE.exists():
        raise FileNotFoundError("Current 15-task evaluation report not found.")

    baseline = load_report(BASELINE_FILE)
    current = load_report(CURRENT_FILE)

    checks = {
        "Task success": (
            baseline["task_success"]["rate"],
            current["task_success"]["rate"],
            "higher",
        ),
        "Tool selection": (
            baseline["tool_selection"]["rate"],
            current["tool_selection"]["rate"],
            "higher",
        ),
        "Argument accuracy": (
            baseline["argument_accuracy"]["rate"],
            current["argument_accuracy"]["rate"],
            "higher",
        ),
        "Combined tool-call accuracy": (
            baseline["combined_tool_call_accuracy"]["rate"],
            current["combined_tool_call_accuracy"]["rate"],
            "higher",
        ),
        "Average execution steps": (
            baseline["execution_steps"]["average_per_task"],
            current["execution_steps"]["average_per_task"],
            "lower",
        ),
    }

    regressions = []

    print("=== AGENT REGRESSION CHECK ===")

    for metric, (old, new, direction) in checks.items():
        if direction == "higher":
            regressed = new < old
        else:
            regressed = new > old

        status = "REGRESSION" if regressed else "PASS"

        print(f"{metric}: baseline={old}, current={new} -> {status}")

        if regressed:
            regressions.append(metric)

    summary = {
        "baseline_file": BASELINE_FILE.name,
        "current_file": CURRENT_FILE.name,
        "metrics_checked": len(checks),
        "regressions_detected": regressions,
        "regression_count": len(regressions),
        "overall_status": "FAIL" if regressions else "PASS",
    }

    output_file = DATA_DIR / "agent_regression_results.json"
    output_file.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print("\nOverall status:", summary["overall_status"])
    print("Regressions detected:", len(regressions))
    print("Saved:", output_file)


if __name__ == "__main__":
    main()

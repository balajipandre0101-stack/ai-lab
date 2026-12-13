"""Day 17 Mini-Project 2: Reuse Day 16 evaluation results as a quality gate."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

REPORT_FILE = (
    ROOT / "day16_evaluation_security" / "data" / "integrated_evaluation_report.json"
)


def main():
    if not REPORT_FILE.exists():
        print("QUALITY GATE FAILED: Day 16 report not found.")
        return 1

    with REPORT_FILE.open(encoding="utf-8") as file:
        report = json.load(file)

    checks = {
        "RAG human review": report["rag_evaluation"]["status"],
        "Agent task evaluation": report["agent_evaluation"]["status"],
        "Protected security": (
            report["security_evaluation"]["protected_tests"]["status"]
        ),
        "Red-team evaluation": (
            report["security_evaluation"]["red_team_tests"]["status"]
        ),
    }

    print("=" * 60)
    print("DAY 17 - MINI-PROJECT 2 QUALITY GATE")
    print("=" * 60)

    failed = []

    for name, status in checks.items():
        print(f"{name}: {status}")
        if status != "PASS":
            failed.append(name)

    if failed:
        print("\nQUALITY GATE: FAILED")
        print("Failed checks:", ", ".join(failed))
        return 1

    print("\nQUALITY GATE: PASSED")
    print("All reused Day 16 evaluation statuses are PASS.")
    print("Note: These are existing results, not freshly rerun tests.")

    return 0


if __name__ == "__main__":
    sys.exit(main())

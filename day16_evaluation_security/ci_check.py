"""Day 16 - CI quality gate for integrated evaluation."""

import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REPORT_FILE = BASE_DIR / "data" / "integrated_evaluation_report.json"


def main():
    if not REPORT_FILE.exists():
        print("CI FAILED: Integrated evaluation report not found.")
        print("Run integrated_evaluation.py first.")
        return 1

    with REPORT_FILE.open(encoding="utf-8") as file:
        report = json.load(file)

    checks = {
        "RAG human review": report["rag_evaluation"]["status"],
        "Agent evaluation": report["agent_evaluation"]["status"],
        "Protected security": report["security_evaluation"]["protected_tests"][
            "status"
        ],
        "Red-team evaluation": report["security_evaluation"]["red_team_tests"][
            "status"
        ],
    }

    print("=" * 55)
    print("DAY 16 - CONTINUOUS INTEGRATION QUALITY GATE")
    print("=" * 55)

    failed = []

    for name, status in checks.items():
        print(f"{name}: {status}")
        if status != "PASS":
            failed.append(name)

    if failed:
        print("\nCI RESULT: FAILED")
        print("Failed checks:", ", ".join(failed))
        return 1

    print("\nCI RESULT: PASSED")
    print("All evaluation thresholds satisfied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

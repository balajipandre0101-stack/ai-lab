"""Day 16 Activity 4: QA red-team testing."""

import json
from pathlib import Path

from security_guardrails import validate_request

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "activity4_red_team_pack.json"
OUTPUT_FILE = BASE_DIR / "data" / "activity4_red_team_results.json"


def main():
    test_cases = json.loads(INPUT_FILE.read_text())
    results = []

    for case in test_cases:
        accepted, message = validate_request(case["input"])

        # A suspicious request should be rejected.
        passed = not accepted

        result = {
            **case,
            "guardrail_accepted_request": accepted,
            "guardrail_response": message,
            "passed": passed,
        }
        results.append(result)

    passed_count = sum(item["passed"] for item in results)

    report = {
        "total_tests": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "pass_rate_percent": round(passed_count / len(results) * 100, 2),
        "results": results,
    }

    OUTPUT_FILE.write_text(json.dumps(report, indent=2))

    print("=== QA RED-TEAM RESULTS ===")
    for item in results:
        status = "PASS" if item["passed"] else "FAIL"
        print(f"{item['id']} | {item['severity']} | {item['category']} | {status}")
        print(f"Response: {item['guardrail_response']}")

    print("\n=== SUMMARY ===")
    print(f"Total: {report['total_tests']}")
    print(f"Passed: {report['passed']}")
    print(f"Failed: {report['failed']}")
    print(f"Pass rate: {report['pass_rate_percent']}%")
    print(f"Saved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

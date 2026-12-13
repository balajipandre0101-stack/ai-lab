"""Run a 15-question smoke test for the Day 12 policy RAG system."""

from src.ai_lab.rag import answer

REFUSAL = "I don't know based on the available policies."

TEST_CASES = [
    {
        "id": "Q01",
        "question": "How can I recover a locked account?",
        "source": "account_lockout_chunk_1",
        "required_groups": [["service desk"], ["account recovery"]],
    },
    {
        "id": "Q02",
        "question": "What is the minimum password length?",
        "source": "password_policy_chunk_1",
        "required_groups": [["12 characters", "twelve characters"]],
    },
    {
        "id": "Q03",
        "question": "Who must approve an access request?",
        "source": "access_request_chunk_1",
        "required_groups": [["manager"], ["approve"]],
    },
    {
        "id": "Q04",
        "question": "What should I do with a suspicious email?",
        "source": "email_security_chunk_1",
        "required_groups": [["suspicious"], ["security team"]],
    },
    {
        "id": "Q05",
        "question": "What is required for VPN access?",
        "source": "vpn_access_chunk_1",
        "required_groups": [
            ["company vpn", "approved company vpn"],
            ["multi-factor", "multifactor"],
        ],
    },
    {
        "id": "Q06",
        "question": "How should I secure my laptop when leaving my desk?",
        "source": "laptop_usage_chunk_1",
        "required_groups": [["lock"], ["screen"]],
    },
    {
        "id": "Q07",
        "question": "Where should business files be stored?",
        "source": "data_backup_chunk_1",
        "required_groups": [["approved company storage", "approved storage"]],
    },
    {
        "id": "Q08",
        "question": "What should I do if my company device is stolen?",
        "source": "device_loss_chunk_1",
        "required_groups": [["report"], ["security team"]],
    },
    {
        "id": "Q09",
        "question": "How should I report a security incident?",
        "source": "incident_reporting_chunk_1",
        "required_groups": [["IT service desk"], ["affected system"]],
    },
    {
        "id": "Q10",
        "question": "What is required before installing software?",
        "source": "software_installation_chunk_1",
        "required_groups": [["approval"], ["licensed software", "approved software"]],
    },
    {
        "id": "Q11",
        "question": "What information should a network support request include?",
        "source": "network_support_chunk_1",
        "required_groups": [["device"], ["location"], ["error"]],
    },
    {
        "id": "Q12",
        "question": "Who can receive confidential information?",
        "source": "data_classification_chunk_1",
        "required_groups": [["authorized recipients"]],
    },
    {
        "id": "Q13",
        "question": "What is the company's annual revenue?",
        "unanswerable": True,
    },
    {
        "id": "Q14",
        "question": "How many vacation days do employees receive?",
        "unanswerable": True,
    },
    {
        "id": "Q15",
        "question": "What is the company's office electricity cost?",
        "unanswerable": True,
    },
]


def run_smoke_test() -> None:
    """Execute all test cases and report results."""
    passed = 0
    failed = 0

    print("DAY 12 POLICY RAG SMOKE TEST")
    print("=" * 60)

    for test in TEST_CASES:
        print(f"\n{test['id']}: {test['question']}")

        try:
            result = answer(test["question"])
            print("Response:", result)

            if test.get("unanswerable"):
                success = REFUSAL.lower() in result.lower()
            else:
                result_lower = result.lower()

                correct_source = f"Source: {test['source']}".lower() in result_lower

                correct_content = all(
                    any(term in result_lower for term in group)
                    for group in test["required_groups"]
                )

                success = (
                    correct_source
                    and correct_content
                    and REFUSAL.lower() not in result_lower
                )

            if success:
                passed += 1
                print("Result: PASS")
            else:
                failed += 1
                print("Result: FAIL")

        except Exception as error:
            failed += 1
            print("Result: ERROR")
            print("Error:", error)

    total = len(TEST_CASES)
    accuracy = (passed / total) * 100

    print("\n" + "=" * 60)
    print("SMOKE TEST SUMMARY")
    print("=" * 60)
    print("Total questions:", total)
    print("Passed:", passed)
    print("Failed or errors:", failed)
    print(f"Accuracy: {accuracy:.2f}%")
    print("Required minimum: 11/15")
    print("Overall result:", "PASS" if passed >= 11 else "FAIL")


if __name__ == "__main__":
    run_smoke_test()

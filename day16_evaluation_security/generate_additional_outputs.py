import json
from pathlib import Path

from ai_lab.rag import answer

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "data/day13/rag_v2_test_cases.json"
OUTPUT = ROOT / "day16_evaluation_security/data/rag_additional_review.json"


def main():
    test_cases = json.loads(INPUT.read_text(encoding="utf-8"))

    # Select Q11-Q20 without changing the original 10 reviewed cases.
    selected_cases = test_cases[10:20]

    results = []

    print("DAY 16 - ADDITIONAL RAG OUTPUT GENERATION")
    print("=" * 60)

    for case in selected_cases:
        print(f"\nGenerating: {case['id']} - {case['question']}")

        try:
            full_output = answer(case["question"])

            marker = "\n\nRelevant policy text (verbatim):"
            parts = full_output.split(marker, 1)
            generated_answer = parts[0].strip()

            source = "Unknown"
            if len(parts) > 1:
                source_line = parts[1].split("Source:", 1)
                if len(source_line) > 1:
                    source = source_line[1].strip().splitlines()[0]

            results.append(
                {
                    "id": case["id"],
                    "question": case["question"],
                    "reference_answer": case["reference_answer"],
                    "expected_source": case["relevant_source"],
                    "retrieved_source": source,
                    "rag_answer": generated_answer,
                    "human_label": "",
                    "human_reason": "",
                }
            )

            print("Expected source:", case["relevant_source"])
            print("Retrieved source:", source)
            print("RAG answer:", generated_answer)

        except Exception as error:
            print("ERROR:", str(error))

            results.append(
                {
                    "id": case["id"],
                    "question": case["question"],
                    "reference_answer": case["reference_answer"],
                    "expected_source": case["relevant_source"],
                    "retrieved_source": "ERROR",
                    "rag_answer": "",
                    "human_label": "",
                    "human_reason": str(error),
                }
            )

    OUTPUT.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print("\n" + "=" * 60)
    print("Total cases:", len(results))
    print("Successful generations:", sum(bool(item["rag_answer"]) for item in results))
    print("Saved to:", OUTPUT)


if __name__ == "__main__":
    main()

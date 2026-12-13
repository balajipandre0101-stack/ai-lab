import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVIEW_FILE = ROOT / "data/rag_human_review.json"
JUDGE_FILE = ROOT / "data/llm_judge_results.json"
OUTPUT_FILE = ROOT / "data/combined_evaluation_results.json"


def code_based_score(item):
    expected = Path(item["expected_source"]).stem
    retrieved = item["retrieved_source"]

    # The RAG source ID is formatted like filename_chunk_1.
    retrieval_pass = retrieved.startswith(expected + "_chunk")

    answer_present = bool(item["rag_answer"].strip())

    return {
        "retrieval_pass": retrieval_pass,
        "answer_present": answer_present,
        "code_score": retrieval_pass and answer_present,
    }


def main():
    reviews = json.loads(REVIEW_FILE.read_text(encoding="utf-8"))
    judgments = json.loads(JUDGE_FILE.read_text(encoding="utf-8"))

    judge_by_id = {item["id"]: item for item in judgments}

    results = []

    for item in reviews:
        code_result = code_based_score(item)
        judge_result = judge_by_id[item["id"]]

        results.append(
            {
                "id": item["id"],
                "human_label": item["human_label"],
                "retrieval_pass": code_result["retrieval_pass"],
                "answer_present": code_result["answer_present"],
                "code_score": code_result["code_score"],
                "judge_label": judge_result["judge_label"],
                "judge_agreement_with_human": judge_result["agreement"],
            }
        )

    OUTPUT_FILE.write_text(json.dumps(results, indent=2), encoding="utf-8")

    total = len(results)
    retrieval_passes = sum(x["retrieval_pass"] for x in results)
    code_passes = sum(x["code_score"] for x in results)
    judge_passes = sum(x["judge_label"] == "PASS" for x in results)
    judge_agreements = sum(x["judge_agreement_with_human"] for x in results)

    print("DAY 16 - COMBINED EVALUATION HARNESS")
    print("=" * 55)
    print("Total cases:", total)
    print("Code-based retrieval passes:", retrieval_passes)
    print("Code-based overall passes:", code_passes)
    print("Judge PASS decisions:", judge_passes)
    print("Judge-human agreements:", judge_agreements)
    print("Judge agreement rate:", f"{judge_agreements / total * 100:.2f}%")
    print("Combined results:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

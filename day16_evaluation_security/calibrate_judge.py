import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

INPUT_FILES = [
    DATA_DIR / "rag_human_review.json",
    DATA_DIR / "rag_additional_review.json",
]

PROMPT_FILE = ROOT / "judge_prompt.txt"
OUTPUT_FILE = DATA_DIR / "judge_calibration_results.json"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:3b"


def call_judge(prompt):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0},
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    return json.loads(result["response"])


def main():
    records = []

    for file_path in INPUT_FILES:
        records.extend(json.loads(file_path.read_text(encoding="utf-8")))

    template = PROMPT_FILE.read_text(encoding="utf-8")
    results = []

    print("DAY 16 - 20-LABEL JUDGE CALIBRATION")
    print("=" * 60)

    for item in records:
        prompt = (
            template.replace("{question}", item["question"])
            .replace("{reference_answer}", item["reference_answer"])
            .replace("{rag_answer}", item["rag_answer"])
        )

        print(f"\nEvaluating {item['id']}...")

        try:
            judgment = call_judge(prompt)
            label = judgment["label"].strip().upper()

            if label not in ("PASS", "FAIL"):
                raise ValueError(f"Invalid label: {label}")

            agreement = label == item["human_label"]

            results.append(
                {
                    "id": item["id"],
                    "human_label": item["human_label"],
                    "judge_label": label,
                    "judge_reason": judgment.get("reason", ""),
                    "agreement": agreement,
                }
            )

            print("Human:", item["human_label"])
            print("Judge:", label)
            print("Agreement:", agreement)

        except Exception as error:
            print("ERROR:", error)

            results.append(
                {
                    "id": item["id"],
                    "human_label": item["human_label"],
                    "judge_label": "ERROR",
                    "judge_reason": str(error),
                    "agreement": False,
                }
            )

    successful = [item for item in results if item["judge_label"] in ("PASS", "FAIL")]

    agreements = sum(item["agreement"] for item in successful)
    disagreements = len(successful) - agreements
    errors = len(results) - len(successful)

    agreement_rate = agreements / len(successful) * 100 if successful else 0

    OUTPUT_FILE.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print("\n" + "=" * 60)
    print("CALIBRATION SUMMARY")
    print("Total human-labelled examples:", len(records))
    print("Successful judge evaluations:", len(successful))
    print("Judge errors:", errors)
    print("Agreements:", agreements)
    print("Disagreements:", disagreements)
    print(f"Agreement rate: {agreement_rate:.2f}%")
    print("Results saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

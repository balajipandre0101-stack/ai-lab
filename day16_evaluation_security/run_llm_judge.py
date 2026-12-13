import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data/rag_human_review.json"
PROMPT_FILE = ROOT / "judge_prompt.txt"
OUTPUT_FILE = ROOT / "data/llm_judge_results.json"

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
    records = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    prompt_template = PROMPT_FILE.read_text(encoding="utf-8")

    results = []

    print("DAY 16 - LLM AS A JUDGE")
    print("=" * 60)

    for item in records:
        prompt = (
            prompt_template.replace("{question}", item["question"])
            .replace("{reference_answer}", item["reference_answer"])
            .replace("{rag_answer}", item["rag_answer"])
        )
        print(f"\nEvaluating {item['id']}...")

        try:
            judgment = call_judge(prompt)

            judge_label = judgment["label"].strip().upper()

            if judge_label not in ("PASS", "FAIL"):
                raise ValueError(f"Unexpected judge label: {judge_label}")

            result = {
                "id": item["id"],
                "human_label": item["human_label"],
                "judge_label": judge_label,
                "judge_reason": judgment.get("reason", ""),
                "agreement": judge_label == item["human_label"],
            }

            results.append(result)

            print("Human label:", item["human_label"])
            print("Judge label:", judge_label)
            print("Judge reason:", result["judge_reason"])
            print("Agreement:", result["agreement"])

        except Exception as error:
            print("ERROR:", str(error))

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

    agreement_rate = agreements / len(successful) * 100 if successful else 0

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("Total cases:", len(results))
    print("Successful judge evaluations:", len(successful))
    print("Judge errors:", len(results) - len(successful))
    print("Agreements:", agreements)
    print("Disagreements:", len(successful) - agreements)
    print(f"Agreement rate: {agreement_rate:.2f}%")
    print("Results saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

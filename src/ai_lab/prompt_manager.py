import json
from pathlib import Path

PROMPT_DIR = Path(__file__).parent / "prompts"


def load_few_shot_examples(currency: str) -> str:
    examples_path = PROMPT_DIR / "invoice_examples.json"

    with examples_path.open(encoding="utf-8") as file:
        examples = json.load(file)

    selected_examples = [
        example for example in examples if example["currency"] == currency.upper()
    ]

    if not selected_examples:
        selected_examples = examples[:1]

    return "\n\n".join(
        (
            f"Input:\n{example['input']}\n"
            f"Expected JSON:\n"
            f"{json.dumps(example['output'], indent=2)}"
        )
        for example in selected_examples
    )


def build_invoice_prompt(invoice_text: str) -> str:
    template_path = PROMPT_DIR / "invoice_extraction_v2.txt"

    template = template_path.read_text(encoding="utf-8")

    currency = "INR"

    for line in invoice_text.splitlines():
        if line.strip().lower().startswith("currency:"):
            currency = line.split(":", 1)[1].strip().upper()
            break

    few_shot_examples = load_few_shot_examples(currency)

    return template.replace(
        "{{few_shot_examples}}",
        few_shot_examples,
    ).replace(
        "{{invoice_context}}",
        invoice_text.strip(),
    )

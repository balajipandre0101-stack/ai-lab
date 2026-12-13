from ai_lab.prompt_manager import build_invoice_prompt


def main() -> None:
    test_cases = [
        ("INR", "ABC Technologies"),
        ("USD", "Global Systems"),
        ("EUR", "Euro Solutions"),
    ]

    for currency, expected_vendor in test_cases:
        invoice_text = (
            f"Invoice Number: TEST-100\n"
            f"Vendor: {expected_vendor}\n"
            f"Date: 2026-12-09\n"
            f"Currency: {currency}\n"
            f"Total Amount: 500"
        )

        prompt = build_invoice_prompt(invoice_text)

        assert expected_vendor in prompt
        assert f'"currency": "{currency}"' in prompt
        assert "<few_shot_examples>" in prompt
        assert "</few_shot_examples>" in prompt
        assert "<invoice_context>" in prompt
        assert "</invoice_context>" in prompt
        assert "{{few_shot_examples}}" not in prompt
        assert "{{invoice_context}}" not in prompt

        print(f"{currency} example selection: PASSED")

    print("\nPrompt template tests: PASSED")


if __name__ == "__main__":
    main()

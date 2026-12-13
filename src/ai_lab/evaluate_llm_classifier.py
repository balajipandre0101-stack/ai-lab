from pathlib import Path
from time import perf_counter

import httpx
from sklearn.metrics import accuracy_score, classification_report, f1_score

from ai_lab.llm_ticket_model import classify_ticket
from ai_lab.ticket_evaluation_data import get_ticket_split


def evaluate_strategy(X_test, y_test, strategy):
    predictions = []
    latencies = []
    errors = []

    print(f"\nRunning {strategy} evaluation...")

    for index, ticket in enumerate(X_test, start=1):
        start = perf_counter()

        try:
            result = classify_ticket(ticket, strategy)
            predictions.append(result.priority)
        except (httpx.HTTPError, ValueError, KeyError) as error:
            predictions.append("ERROR")
            errors.append(f"Ticket {index}: {error}")

        latencies.append(perf_counter() - start)

        print(f"Completed {index}/{len(X_test)}")

    accuracy = accuracy_score(
        y_test,
        predictions,
    )

    f1 = f1_score(
        y_test,
        predictions,
        labels=["High", "Medium", "Low"],
        average="macro",
        zero_division=0,
    )

    return {
        "strategy": strategy,
        "accuracy": accuracy,
        "macro_f1": f1,
        "latencies": latencies,
        "predictions": predictions,
        "errors": errors,
    }


def main():
    _, X_test, _, y_test = get_ticket_split()

    results = []

    for strategy in ["zero_shot", "few_shot"]:
        results.append(evaluate_strategy(X_test, y_test, strategy))

    report = [
        "DAY 11 - LLM TICKET CLASSIFIER EVALUATION",
        "Model: llama3.2:3b",
        f"Test tickets: {len(X_test)}",
    ]

    for result in results:
        report.extend(
            [
                f"\n--- {result['strategy'].upper()} ---",
                f"Accuracy: {result['accuracy']:.4f}",
                f"Macro F1: {result['macro_f1']:.4f}",
                f"Errors: {len(result['errors'])}",
                "Classification report:",
                classification_report(
                    y_test,
                    result["predictions"],
                    labels=["High", "Medium", "Low"],
                    zero_division=0,
                ),
            ]
        )

        if result["errors"]:
            report.extend(result["errors"])

        report.append("\nTicket-level results:")

        for ticket, actual, predicted in zip(
            X_test,
            y_test,
            result["predictions"],
        ):
            report.append(
                f"Actual: {actual} | Predicted: {predicted} | Ticket: {ticket}"
            )

    output = "\n".join(report)
    print("\n" + output)

    evidence_dir = Path("evidence/day11")
    evidence_dir.mkdir(parents=True, exist_ok=True)

    (evidence_dir / "llm_classifier_evaluation.txt").write_text(
        output,
        encoding="utf-8",
    )

    print("\nEvidence saved: evidence/day11/llm_classifier_evaluation.txt")


if __name__ == "__main__":
    main()

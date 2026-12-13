from pathlib import Path
from time import perf_counter

import httpx
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import Pipeline

from ai_lab.llm_ticket_model import classify_ticket
from ai_lab.ticket_evaluation_data import get_ticket_split


def calculate_metrics(actual, predicted):
    return {
        "accuracy": accuracy_score(actual, predicted),
        "macro_f1": f1_score(
            actual,
            predicted,
            labels=["High", "Medium", "Low"],
            average="macro",
            zero_division=0,
        ),
    }


def evaluate_llm(X_test, y_test, strategy):
    predictions = []
    latencies = []

    print(f"\nEvaluating {strategy}...")

    for index, ticket in enumerate(X_test, start=1):
        start = perf_counter()

        try:
            result = classify_ticket(ticket, strategy)
            predictions.append(result.priority)
        except (httpx.HTTPError, ValueError, KeyError) as error:
            print(f"Ticket {index} failed: {error}")
            predictions.append("ERROR")

        latencies.append(perf_counter() - start)
        print(f"Completed {index}/{len(X_test)}")

    metrics = calculate_metrics(y_test, predictions)
    metrics["p95_latency"] = np.percentile(latencies, 95)
    metrics["predictions"] = predictions

    return metrics


def evaluate_ml(X_train, y_train, X_test, y_test):
    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )

    model.fit(X_train, y_train)

    predictions = []
    latencies = []

    for ticket in X_test:
        start = perf_counter()
        prediction = model.predict([ticket])[0]
        latencies.append(perf_counter() - start)
        predictions.append(prediction)

    metrics = calculate_metrics(y_test, predictions)
    metrics["p95_latency"] = np.percentile(latencies, 95)
    metrics["predictions"] = predictions

    return metrics


def main():
    X_train, X_test, y_train, y_test = get_ticket_split()

    zero_shot = evaluate_llm(X_test, y_test, "zero_shot")
    few_shot = evaluate_llm(X_test, y_test, "few_shot")
    ml_baseline = evaluate_ml(
        X_train,
        y_train,
        X_test,
        y_test,
    )

    results = {
        "Zero-shot LLM": zero_shot,
        "Few-shot LLM": few_shot,
        "TF-IDF + Logistic Regression": ml_baseline,
    }

    report = [
        "DAY 11 - FINAL MODEL COMPARISON",
        "Test tickets: 21",
        "LLM model: llama3.2:3b",
        "ML model: TF-IDF + Logistic Regression",
        "LLM direct API cost: $0 (local Ollama; hardware excluded)",
        "Cost per 1,000 LLM tickets: $0 direct API cost",
        "\n--- COMPARISON RESULTS ---",
    ]

    for name, metrics in results.items():
        report.extend(
            [
                f"\n{name}",
                f"Accuracy: {metrics['accuracy']:.4f}",
                f"Macro F1: {metrics['macro_f1']:.4f}",
                f"p95 inference latency: {metrics['p95_latency']:.4f} seconds",
            ]
        )

    output = "\n".join(report)
    print("\n" + output)

    evidence_dir = Path("evidence/day11")
    evidence_dir.mkdir(parents=True, exist_ok=True)

    (evidence_dir / "final_model_comparison.txt").write_text(
        output,
        encoding="utf-8",
    )

    print("\nEvidence saved: evidence/day11/final_model_comparison.txt")


if __name__ == "__main__":
    main()

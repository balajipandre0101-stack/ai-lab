import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    PrecisionRecallDisplay,
    RocCurveDisplay,
    precision_recall_curve,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def main():
    # Load dataset: 0 = malignant, 1 = benign
    dataset = load_breast_cancer()
    X = dataset.data
    y = dataset.target

    # Keep a separate test set for final evaluation
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Split training data again to select a threshold without using test data
    X_fit, X_valid, y_fit, y_valid = train_test_split(
        X_train, y_train, test_size=0.2, random_state=42, stratify=y_train
    )

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(C=0.1, max_iter=5000)),
        ]
    )

    # Choose threshold using validation data
    model.fit(X_fit, y_fit)
    malignant_index = list(model.classes_).index(0)
    validation_probabilities = model.predict_proba(X_valid)[:, malignant_index]

    y_valid_malignant = (y_valid == 0).astype(int)
    precision, recall, thresholds = precision_recall_curve(
        y_valid_malignant, validation_probabilities
    )

    # Find a threshold that maintains at least 90% malignant-case recall
    valid_indices = np.where(recall[:-1] >= 0.90)[0]

    if len(valid_indices) == 0:
        raise ValueError("No threshold achieved recall of at least 0.90.")

    best_index = valid_indices[np.argmax(precision[:-1][valid_indices])]
    selected_threshold = thresholds[best_index]

    print(f"Selected threshold: {selected_threshold:.4f}")
    print(f"Validation precision: {precision[best_index]:.4f}")
    print(f"Validation recall: {recall[best_index]:.4f}")

    # Refit on all training data, then evaluate on untouched test data
    model.fit(X_train, y_train)
    test_probabilities = model.predict_proba(X_test)[:, malignant_index]
    y_test_malignant = (y_test == 0).astype(int)

    auc_score = roc_auc_score(y_test_malignant, test_probabilities)
    print(f"\nTest ROC-AUC: {auc_score:.4f}")

    # Plot ROC and Precision-Recall curves
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    RocCurveDisplay.from_predictions(y_test_malignant, test_probabilities, ax=axes[0])
    axes[0].set_title("ROC Curve")

    PrecisionRecallDisplay.from_predictions(
        y_test_malignant, test_probabilities, ax=axes[1]
    )
    axes[1].set_title("Precision-Recall Curve")

    fig.suptitle("Logistic Regression – Malignant Case Detection")
    plt.tight_layout()

    plt.savefig("evidence/day10/activity4_roc_pr.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    main()

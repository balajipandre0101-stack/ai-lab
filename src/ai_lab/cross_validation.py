from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def main():
    # Load dataset
    dataset = load_breast_cancer()
    X = dataset.data
    y = dataset.target

    # Define 5-fold stratified cross-validation
    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    # Model 1: Logistic Regression with preprocessing
    logistic_model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(max_iter=5000)),
        ]
    )

    # Model 2: Random Forest
    random_forest_model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
    )

    models = {
        "Logistic Regression": logistic_model,
        "Random Forest": random_forest_model,
    }

    print("5-Fold Cross-Validation Results")
    print("-" * 45)

    for name, model in models.items():
        scores = cross_val_score(
            model,
            X,
            y,
            cv=cv,
            scoring="accuracy",
            n_jobs=-1,
        )

        print(f"\n{name}")
        print("Individual fold scores:", scores.round(4))
        print(f"Mean accuracy: {scores.mean():.4f}")
        print(f"Standard deviation: {scores.std():.4f}")

    print("\nCross-validation comparison completed.")


if __name__ == "__main__":
    main()

from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def main():
    # Load dataset
    dataset = load_breast_cancer()
    X = dataset.data
    y = dataset.target

    # Split dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Create preprocessing and model pipeline
    pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(max_iter=5000)),
        ]
    )

    # Define hyperparameter search
    param_grid = {"model__C": [0.01, 0.1, 1, 10, 100]}

    # Evaluate multiple metrics and select the model by recall
    scoring = {
        "precision": "precision",
        "recall": "recall",
        "f1": "f1",
    }

    grid_search = GridSearchCV(
        estimator=pipeline,
        param_grid=param_grid,
        scoring=scoring,
        refit="recall",
        cv=5,
        n_jobs=-1,
    )

    # Train and tune using training data only
    grid_search.fit(X_train, y_train)

    # Evaluate selected model on the untouched test set
    best_model = grid_search.best_estimator_
    y_pred = best_model.predict(X_test)

    print("Best Parameters:", grid_search.best_params_)
    print(f"Best Cross-Validation Recall: {grid_search.best_score_:.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            y_pred,
            target_names=dataset.target_names,
        )
    )

    print("\nGridSearchCV multi-metric evaluation completed.")


if __name__ == "__main__":
    main()

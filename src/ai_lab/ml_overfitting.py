import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def main():
    # Load dataset
    dataset = load_breast_cancer()
    X = dataset.data
    y = dataset.target

    # Split dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    depths = range(1, 16)
    train_accuracies = []
    test_accuracies = []

    # Train models with different depths
    for depth in depths:
        model = DecisionTreeClassifier(
            max_depth=depth,
            random_state=42,
        )

        model.fit(X_train, y_train)

        train_predictions = model.predict(X_train)
        test_predictions = model.predict(X_test)

        train_accuracy = accuracy_score(y_train, train_predictions)
        test_accuracy = accuracy_score(y_test, test_predictions)

        train_accuracies.append(train_accuracy)
        test_accuracies.append(test_accuracy)

        print(
            f"Depth {depth:2}: "
            f"Train Accuracy = {train_accuracy:.4f}, "
            f"Test Accuracy = {test_accuracy:.4f}"
        )

    # Plot accuracy curves
    plt.figure(figsize=(10, 6))
    plt.plot(depths, train_accuracies, marker="o", label="Training Accuracy")
    plt.plot(depths, test_accuracies, marker="s", label="Testing Accuracy")

    plt.xlabel("Decision Tree Max Depth")
    plt.ylabel("Accuracy")
    plt.title("Training vs Testing Accuracy - Overfitting Analysis")
    plt.xticks(list(depths))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig("evidence/day10/activity2_overfitting.png")
    plt.show()

    print("\nOverfitting analysis completed.")
    print("Plot saved to evidence/day10/activity2_overfitting.png")


if __name__ == "__main__":
    main()

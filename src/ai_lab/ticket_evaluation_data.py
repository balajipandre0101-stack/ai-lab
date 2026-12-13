from sklearn.model_selection import train_test_split

from ai_lab.ticket_priority_classifier import create_ticket_dataset


def get_ticket_split():
    df = create_ticket_dataset()

    X = df["ticket_text"]
    y = df["priority"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    return X_train, X_test, y_train, y_test


if __name__ == "__main__":
    X_train, X_test, y_train, y_test = get_ticket_split()

    print("Ticket evaluation dataset")
    print("-------------------------")
    print(f"Training tickets: {len(X_train)}")
    print(f"Testing tickets: {len(X_test)}")
    print("\nTest class distribution:")
    print(y_test.value_counts().to_string())

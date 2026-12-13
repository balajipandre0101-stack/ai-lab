import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_predict,
    cross_val_score,
    train_test_split,
)
from sklearn.pipeline import Pipeline


def create_ticket_dataset():
    tickets = [
        ("Production server is down for all users", "High"),
        ("Network outage affecting the entire office", "High"),
        ("Security breach detected on company laptop", "High"),
        ("Payment system is unavailable", "High"),
        ("Critical database failure affecting operations", "High"),
        ("Company email service is down for everyone", "High"),
        ("Ransomware alert detected on employee computer", "High"),
        ("Business application outage across departments", "High"),
        ("VPN failure preventing all remote employees from working", "High"),
        ("Major data loss reported in shared storage", "High"),
        ("Employee cannot access important project application", "Medium"),
        ("Laptop frequently freezes during work", "Medium"),
        ("Printer is not working in the finance department", "Medium"),
        ("VPN connection fails for one employee", "Medium"),
        ("Unable to access shared department folder", "Medium"),
        ("Software installation failed on work laptop", "Medium"),
        ("Email attachments are not downloading", "Medium"),
        ("WiFi connection is unstable in one office area", "Medium"),
        ("Employee account is locked and login is blocked", "Medium"),
        ("Application is running very slowly", "Medium"),
        ("Request installation of a PDF reader", "Low"),
        ("Need access to the training portal", "Low"),
        ("Request a new computer mouse", "Low"),
        ("Please update my desktop wallpaper", "Low"),
        ("Request access to a general information folder", "Low"),
        ("Need help setting up email signature", "Low"),
        ("Request a software user guide", "Low"),
        ("Need assistance connecting a second monitor", "Low"),
        ("Request keyboard replacement", "Low"),
        ("How can I change my desktop theme", "Low"),
        # Additional High priority tickets
        ("Customer database is inaccessible during business hours", "High"),
        ("All employees are unable to connect to the company network", "High"),
        ("Critical security vulnerability detected on production server", "High"),
        ("Main business application has stopped responding", "High"),
        ("Company-wide authentication service is unavailable", "High"),
        ("Backup system failure has put business data at risk", "High"),
        ("Multiple departments cannot process customer orders", "High"),
        ("Data centre connectivity failure affecting operations", "High"),
        ("Critical application crashes whenever users log in", "High"),
        ("Suspected unauthorized access to sensitive company files", "High"),
        # Additional Medium priority tickets
        ("One employee cannot connect to the office printer", "Medium"),
        ("Excel application crashes when opening large files", "Medium"),
        ("Employee cannot access the department reporting tool", "Medium"),
        ("Laptop battery drains quickly during meetings", "Medium"),
        ("Shared drive access is failing for one team", "Medium"),
        ("Employee experiences repeated application login errors", "Medium"),
        ("Conference room display is not detecting the laptop", "Medium"),
        ("Email synchronization is delayed for one employee", "Medium"),
        ("Business software installation is pending for a user", "Medium"),
        ("Remote desktop disconnects occasionally during work", "Medium"),
        # Additional Low priority tickets
        ("Request information about available software tools", "Low"),
        ("Need instructions for changing the email password", "Low"),
        ("Request a laptop stand for the workstation", "Low"),
        ("Please add a shortcut to the desktop", "Low"),
        ("Request access to the optional learning materials", "Low"),
        ("Need guidance on using the company intranet", "Low"),
        ("Request a replacement mouse pad", "Low"),
        ("Please update the profile display picture", "Low"),
        ("Request instructions for booking a meeting room", "Low"),
        ("Need help changing the default browser", "Low"),
        # Additional varied High priority tickets
        ("Staff across the company cannot use the payroll system", "High"),
        ("Core network switches have failed at the main office", "High"),
        ("Customer records have disappeared from the production database", "High"),
        ("All users are locked out of the identity management platform", "High"),
        ("Malware infection spreading across multiple workstations", "High"),
        ("Online transaction processing has completely stopped", "High"),
        ("Company-wide file server is unavailable", "High"),
        ("Critical backup recovery has failed after a system outage", "High"),
        ("Production website is returning errors to all customers", "High"),
        ("Sensitive employee information may have been exposed", "High"),
        ("Business operations stopped after a major server failure", "High"),
        ("Multiple offices have lost internet connectivity", "High"),
        ("Database corruption is affecting customer transactions", "High"),
        ("Security monitoring reports an active cyberattack", "High"),
        ("The main authentication platform is down for all staff", "High"),
        # Additional varied Medium priority tickets
        ("A single employee receives repeated blue screen errors", "Medium"),
        ("Department shared printer produces blank pages", "Medium"),
        ("One user's Outlook application keeps disconnecting", "Medium"),
        ("Laptop microphone is not detected during meetings", "Medium"),
        ("Employee cannot open a particular spreadsheet", "Medium"),
        ("Access to the team calendar is denied for one user", "Medium"),
        ("Desktop computer takes several minutes to start", "Medium"),
        ("One workstation cannot detect the office WiFi", "Medium"),
        ("Internal application shows an error for one department", "Medium"),
        ("Employee cannot install an approved business application", "Medium"),
        ("External monitor flickers intermittently", "Medium"),
        ("One user is unable to reset their account password", "Medium"),
        ("File uploads fail intermittently in the project portal", "Medium"),
        ("Headset audio is distorted during support calls", "Medium"),
        ("A department user cannot access monthly reports", "Medium"),
        # Additional varied Low priority tickets
        ("Please provide instructions for using the meeting software", "Low"),
        ("Request a laptop carrying case", "Low"),
        ("Need help adjusting screen brightness", "Low"),
        ("Please install an optional browser extension", "Low"),
        ("Request information about the company holiday calendar", "Low"),
        ("Need instructions for setting up a desktop shortcut", "Low"),
        ("Request a spare USB cable", "Low"),
        ("Please change the default font in my email", "Low"),
        ("Need guidance on accessing online training courses", "Low"),
        ("Request a mouse with an ergonomic design", "Low"),
        ("Please provide documentation for the expense portal", "Low"),
        ("Request help organizing desktop icons", "Low"),
        ("Need instructions for using the company directory", "Low"),
        ("Request an additional notebook for IT training", "Low"),
        ("Please update the time zone displayed on my computer", "Low"),
    ]

    return pd.DataFrame(tickets, columns=["ticket_text", "priority"])


def main():
    df = create_ticket_dataset()

    X = df["ticket_text"]
    y = df["priority"]

    # Stratified split preserves class proportions
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    # TF-IDF and Logistic Regression pipeline
    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )

    # Cross-validation on training data only
    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    cv_scores = cross_val_score(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring="accuracy",
    )

    print("Cross-Validation Results")
    print("------------------------")
    print("Fold scores:", cv_scores.round(4))
    print(f"Mean accuracy: {cv_scores.mean():.4f}")

    # Train final model
    pipeline.fit(X_train, y_train)

    # Evaluate on test data
    y_pred = pipeline.predict(X_test)

    print("\nTest Results")
    print("------------")
    print(f"Test accuracy: {accuracy_score(y_test, y_pred):.4f}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            y_pred,
            labels=["High", "Medium", "Low"],
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(
        confusion_matrix(
            y_test,
            y_pred,
            labels=["High", "Medium", "Low"],
        )
    )
    # Save the trained pipeline
    joblib.dump(pipeline, "ticket_priority_model.joblib")
    print("\nTrained model saved as ticket_priority_model.joblib")

    # Error analysis using out-of-fold predictions
    print("\nOut-of-Fold Error Analysis")
    print("--------------------------")

    oof_predictions = cross_val_predict(
        pipeline,
        X,
        y,
        cv=StratifiedKFold(
            n_splits=5,
            shuffle=True,
            random_state=42,
        ),
    )

    error_df = pd.DataFrame(
        {
            "ticket_text": X,
            "actual_priority": y,
            "predicted_priority": oof_predictions,
        }
    )

    misclassified = error_df[
        error_df["actual_priority"] != error_df["predicted_priority"]
    ]

    print(f"Total tickets examined: {len(error_df)}")
    print(f"Misclassified tickets: {len(misclassified)}")

    print("\nMisclassified Ticket Details:")
    print(misclassified.to_string(index=False))


if __name__ == "__main__":
    main()

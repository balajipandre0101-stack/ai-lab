# Model Card – IT Ticket Priority Classifier

## 1. Model Overview

**Model Name:** IT Ticket Priority Classifier  
**Model Type:** Text Classification  
**Algorithm:** Logistic Regression  
**Text Processing:** TF-IDF (Term Frequency–Inverse Document Frequency)  
**Framework:** Python, Scikit-learn  
**Model File:** `ticket_priority_model.joblib`

## 2. Purpose

The model predicts the priority of an IT support ticket based on its description.

It classifies tickets into three categories:

- **High:** Critical incidents involving outages, security risks or major business disruption.
- **Medium:** Issues affecting an employee or department's ability to work.
- **Low:** General requests, minor issues and informational support requests.

# 3. Dataset Information

- Dataset size: 105 ticket examples.
- Input feature: Ticket description (`ticket_text`).
- Target variable: Ticket priority (`priority`).
- High priority: 35 examples.
- Medium priority: 35 examples.
- Low priority: 35 examples.
- Dataset type: Synthetic educational dataset.
- Train/test split: 80% training and 20% testing.
- Random state: 42.
- Stratification: Enabled to preserve class proportions in the train/test split and cross-validation.

## 4. Model Architecture

The model uses a Scikit-learn Pipeline containing:

1. TF-IDF Vectorizer – converts text into numerical features.
2. Logistic Regression – predicts the ticket priority category.

The pipeline keeps text preprocessing and classification together to support consistent training and prediction.

## Evaluation Results

The model was evaluated using 5-fold stratified cross-validation and a separate stratified test set.

**Dataset:** 105 synthetic IT support tickets  
**Class distribution:** 35 High, 35 Medium, 35 Low

**Cross-validation results:**
- Fold scores: 1.0000, 1.0000, 0.8824, 0.8824, 0.8750
- Mean accuracy: 92.79%

**Test results:**
- Test samples: 21
- Test accuracy: 95.24%

| Priority | Precision | Recall | F1-score |
|---|---:|---:|---:|
| High | 1.00 | 0.86 | 0.92 |
| Medium | 0.88 | 1.00 | 0.93 |
| Low | 1.00 | 1.00 | 1.00 |

**Confusion matrix:**

```text
[[6 1 0]
 [0 7 0]
 [0 0 7]]
```

## Error Analysis

Out-of-fold predictions were generated using stratified 5-fold cross-validation across all 105 tickets.

- Total tickets examined: 105
- Correct predictions: 97
- Misclassified tickets: 8
- Error rate: 7.62%

The eight observed misclassifications were:

| Actual Priority | Predicted Priority | Ticket |
|---|---|---|
| High | Medium | Ransomware alert detected on employee computer |
| High | Medium | Major data loss reported in shared storage |
| Medium | High | Email attachments are not downloading |
| High | Medium | Suspected unauthorized access to sensitive company files |
| Medium | High | Excel application crashes when opening large files |
| High | Medium | Sensitive employee information may have been exposed |
| Medium | Low | Desktop computer takes several minutes to start |
| Medium | Low | File uploads fail intermittently in the project portal |

The evaluation produced eight misclassifications rather than the 20 requested by the original exercise. No additional errors have been fabricated. The eight observed cases are documented for qualitative review.

## Updated Conclusion

The expanded synthetic dataset produced 92.79% mean cross-validation accuracy and 95.24% test accuracy. The model demonstrates promising performance on this dataset, but further testing with real-world IT support tickets and a broader range of wording is required before production use.
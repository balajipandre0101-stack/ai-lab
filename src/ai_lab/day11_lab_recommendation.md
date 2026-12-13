# Day 11 Practical Lab
## LLM Ticket Classifier vs ML Baseline

### 1. Objective

Compare zero-shot and few-shot LLM classification against a traditional machine-learning ticket priority classifier.

### 2. Experimental Setup

- Dataset: 105 IT support tickets
- Training records: 84
- Test records: 21
- Data split: Stratified 80/20
- Random state: 42
- LLM provider: Ollama (local)
- LLM model: llama3.2:3b
- ML model: TF-IDF + Logistic Regression
- Structured output validation: Pydantic

### 3. Evaluation Results

| Metric | Zero-shot LLM | Few-shot LLM | ML Baseline |
|---|---:|---:|---:|
| Accuracy | 95.24% | 95.24% | 95.24% |
| Macro F1 | 0.9521 | 0.9521 | 0.9521 |
| p95 latency | 2.9238 s | 3.0629 s | 0.0007 s |

### 4. Cost Analysis

The LLM was executed locally using Ollama. Therefore, there were no direct API charges.

- Direct API cost: $0
- Cost per 1,000 tickets in direct API charges: $0
- Hardware, electricity and infrastructure costs are excluded.

### 5. Key Findings

- All three approaches achieved the same accuracy and macro F1 score on the 21-ticket test set.
- Zero-shot prompting was slightly faster than few-shot prompting.
- Few-shot prompting did not improve the measured classification performance.
- The traditional ML model had substantially lower inference latency.
- Both LLM approaches produced structured priority predictions validated using Pydantic.

### 6. Recommendation

Use TF-IDF + Logistic Regression as the primary classifier for routine IT support tickets because it achieved the same measured classification performance with significantly lower inference latency.

LLM-based classification can be considered as a complementary approach for complex or ambiguous tickets where contextual interpretation and natural-language explanations may be useful.

### 7. Limitations

- The test dataset contained only 21 tickets.
- Only one local LLM model was evaluated.
- Zero-shot and few-shot results were based on one evaluation run per strategy.
- The reported direct API cost excludes hardware, electricity and infrastructure expenses.
- OpenAI API evaluation was unavailable because the account had no remaining API credits.
- Ollama was used as the LLM provider; two independent API providers were not evaluated.
- The p95 latency values were measured from a single sequential evaluation, not repeated independent benchmark runs.

### 8. Conclusion

The experiment demonstrated that the traditional ML classifier matched the tested local LLM approaches in accuracy and macro F1 while providing much lower inference latency.

Based on the measured results, the ML model is the preferred option for routine ticket priority classification. LLMs may provide additional value for cases requiring more contextual understanding.

The results should be treated as an initial comparison because the test set was small and repeated benchmark runs were not performed.
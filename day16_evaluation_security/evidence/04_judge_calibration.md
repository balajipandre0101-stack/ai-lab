
# Day 16 – LLM Judge Calibration Report

## Objective
Calibrate the LLM-as-a-Judge evaluator using 20 human-labelled RAG examples.

## Configuration
- Model: Ollama llama3.2:3b
- Dataset: Q01–Q20
- Human labels: 20
- Evaluation criteria: Correctness, completeness, grounding and relevance.
- Temperature: 0

## Calibration Results

| Metric | Result |
|---|---:|
| Total human-labelled examples | 20 |
| Successful judge evaluations | 20 |
| Judge errors | 0 |
| Agreements | 19 |
| Disagreements | 1 |
| Agreement rate | 95% |

## Disagreement Analysis

Case: Q09

- Human decision: PASS
- Judge decision: FAIL

The generated answer correctly identified the IT security team but included an unnecessary qualification suggesting that the recipient was not specifically mentioned.

The disagreement demonstrates that automated judges may interpret cautious or contradictory wording differently from human reviewers.

## Conclusion

The judge achieved 95% agreement with human labels across 20 examples, with no evaluation errors. This provides a strong initial calibration result for the selected dataset.

Human review should remain available for disagreements and ambiguous responses.

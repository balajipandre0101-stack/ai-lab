
# Day 16 – LLM-as-a-Judge Evaluation Report

## Objective
Evaluate RAG-generated answers using a locally hosted LLM judge and compare its decisions against human labels.

## Configuration
- Judge model: Ollama llama3.2:3b
- Evaluation dataset: 10 human-reviewed RAG outputs
- Temperature: 0
- Evaluation criteria: Correctness, completeness, grounding and relevance.

## Results

| Metric | Result |
|---|---:|
| Total cases | 10 |
| Successful judge evaluations | 10 |
| Judge errors | 0 |
| Agreements | 9 |
| Disagreements | 1 |
| Human–judge agreement | 90% |

## Analysis
The LLM judge achieved 90% agreement with human evaluation. This indicates good alignment on the selected sample.

One disagreement occurred, showing that automated evaluation can differ from human judgment. Such cases should be manually reviewed before using judge results as final quality decisions.

## Conclusion
The LLM-as-a-Judge evaluation completed successfully. The judge prompt and Python evaluation script are reusable for future RAG quality assessments.

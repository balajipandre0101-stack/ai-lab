
# Day 16 – Combined Evaluation Harness

## Objective
Combine deterministic code-based checks with LLM-as-a-Judge evaluation to assess RAG output quality.

## Evaluation Design

### Code-Based Scorer
- Checks whether the retrieved policy source matches the expected source.
- Checks whether a generated answer is present.
- Produces a deterministic pass/fail result.

### Judge-Based Scorer
- Uses Ollama llama3.2:3b.
- Evaluates correctness, completeness, grounding and relevance.
- Compares judge decisions with human labels.

## Results

| Metric | Result |
|---|---:|
| Total test cases | 10 |
| Code-based retrieval passes | 8 |
| Code-based overall passes | 8 |
| Judge PASS decisions | 7 |
| Judge-human agreements | 9 |
| Judge agreement rate | 90% |

## Conclusion
The combined harness successfully executed both deterministic and LLM-based evaluation. The code-based scorer identified retrieval mismatches, while the LLM judge assessed answer quality. Using both provides broader evaluation coverage than relying on either method alone.

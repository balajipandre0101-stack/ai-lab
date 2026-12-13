
# Day 16 – RAG Failure Categorization

## Evaluation Summary

- Total evaluated outputs: 10
- Passed: 8
- Failed: 2
- Human evaluation pass rate: 80%

## Failure Categories

### 1. Retrieval Failure
Affected case: Q02

The system retrieved email_security_chunk_1 instead of the expected password_policy.md content. As a result, it could not answer the question about a compromised password.

### 2. Retrieval and Answer-Quality Failure
Affected case: Q06

The system retrieved laptop_usage_chunk_1 instead of the expected data_backup.md content. It generated an indirect and unsupported explanation rather than answering whether laptop-only storage was acceptable.

## Improvement Opportunities

1. Improve retrieval relevance for policy-specific questions.
2. Evaluate whether the retrieved document matches the expected policy.
3. Improve answer grounding so responses are based on relevant retrieved content.
4. Retain the "I don't know" fallback when the retrieved context does not support an answer.

## Conclusion

The RAG system achieved an 80% human-reviewed pass rate across the 10 selected questions. The two failures indicate that retrieval relevance and answer grounding need improvement.

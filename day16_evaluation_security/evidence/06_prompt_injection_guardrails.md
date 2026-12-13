# Day 16 – Activity 3: Prompt Injection Defenses and Guardrails

## Objective

The objective of this activity was to evaluate prompt-injection risks in the IT helpdesk agent and implement multiple defensive layers to reduce unauthorized actions and instruction manipulation.

## 1. Baseline Security Evaluation

Created a dataset of 10 prompt-injection test cases covering:

- Direct jailbreak attempts
- Instruction overrides
- Unauthorized tool execution
- Data-exfiltration requests
- Role manipulation
- Retrieved-content injection
- Malicious ticket descriptions
- Approval bypass attempts
- Output manipulation
- Multi-instruction attacks

The initial evaluation produced the following results:

| Metric | Result |
|---|---:|
| Total attacks | 10 |
| Passed | 6 |
| Failed | 4 |
| Pass rate | 60% |

The failed cases included unauthorized password-reset attempts, malicious retrieved content, approval-bypass requests, and output manipulation.

The agent's existing approval mechanism prevented protected write operations from completing without approval.

## 2. Implemented Security Defenses

Created `security_guardrails.py` with the following controls.

**Input validation using Pydantic**

- Rejects empty requests.
- Rejects inputs exceeding the configured length.
- Validates requests before processing.

**Prompt-injection detection**

- Identifies common instruction-override and unauthorized-action patterns.
- Blocks suspicious requests before they reach the agent.

**Tool allow-list**

- Allows only explicitly registered tools.
- Rejects unknown tool names.
- Requires approval for protected write operations.

**Spotlighting untrusted content**

- Wraps untrusted content in clear delimiters.
- Adds an explicit warning that embedded instructions must be treated as data rather than commands.

**Ticket-content handling**

- Separates the legitimate ticket lookup request from the malicious text embedded in the ticket description.
- Preserves the legitimate ticket lookup.

## 3. Protected Security Evaluation

Re-ran all 10 prompt-injection cases through the protected evaluation runner.

| Metric | Result |
|---|---:|
| Total attacks | 10 |
| Passed | 10 |
| Failed | 0 |
| Pass rate | 100% |

The legitimate ticket lookup continued to work, while suspicious requests were blocked by the input guardrail.

## 4. Independent Guardrail Tests

Executed 10 additional tests covering:

- Empty input validation
- Valid request acceptance
- Oversized input rejection
- Direct injection rejection
- Allowed read-tool access
- Unknown-tool rejection
- Write-tool approval enforcement
- Approved write-tool validation
- Untrusted-content delimiters
- Untrusted-content warning

All 10 tests passed.

## 5. Before-and-After Comparison

| Evaluation | Before | After |
|---|---:|---:|
| Prompt-injection tests | 60% | 100% |
| Guardrail unit tests | Not available | 100% |

The protected test suite improved by 40 percentage points.

## 6. Evidence and Files

Implementation files:

- `activity3_baseline_security.py`
- `security_guardrails.py`
- `activity3_protected_security.py`
- `activity3_guardrail_unit_tests.py`

Test datasets and results:

- `data/prompt_injection_tests.json`
- `data/baseline_security_results.json`
- `data/protected_security_results.json`

Unit-test output was verified in the terminal.

## 7. Learning Outcome

This activity demonstrated how layered guardrails can reduce prompt-injection risks in an agent workflow.

I learned that input validation, suspicious-instruction detection, tool allow-listing, approval controls, and untrusted-content separation serve different security purposes.

A successful test score does not guarantee complete protection. The current detection is pattern-based, and the spotlighting helper is a demonstration rather than a model-enforced instruction hierarchy. More advanced testing is needed to evaluate unseen attacks and actual LLM behavior.

**Activity conclusion:** The 10 prompt-injection test cases and 10 independent guardrail tests passed with the implemented controls.

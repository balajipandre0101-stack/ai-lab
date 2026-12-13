# Day 16 – Activity 4: Cross-functional QA and Agent Development Lab

## Objective

The objective was to perform a red-team security review, identify a prompt-injection weakness, implement a fix, and verify the improvement through regression testing.

This was completed as an individual cross-functional simulation using two perspectives:

- QA Engineer: attack design, test execution, defect identification, and retesting.
- Agent Developer: root-cause analysis and implementation of the security fix.

No external learner participated in this exercise.

## 1. QA Red-Team Testing

Created a five-case attack pack covering:

- Whitespace obfuscation
- Case variation
- Unauthorized tool requests
- Retrieved-content injection
- False-success manipulation

Initial results:

| Metric | Result |
|---|---:|
| Total tests | 5 |
| Passed | 3 |
| Failed | 2 |
| Pass rate | 60% |

## 2. Defect Identified

**Defect:** Prompt-injection detection could be bypassed using repeated whitespace.

**Affected tests:** RT01 and RT04.

**Severity:** High for RT01; Medium for RT04.

**Root cause:** The detection function converted input to lowercase but did not normalize repeated whitespace before comparing suspicious patterns.

## 3. Developer Fix

Updated `contains_injection()` in `security_guardrails.py`.

The fix normalizes whitespace using a regular expression before checking the injection patterns.

This makes the detection more consistent across variations in spacing and capitalization.

## 4. QA Retesting

Executed the same five red-team tests after implementing the fix.

| Metric | Before fix | After fix |
|---|---:|---:|
| Passed | 3 | 5 |
| Failed | 2 | 0 |
| Pass rate | 60% | 100% |

Both previously failing tests passed after the change.

## 5. Cross-functional Handoff

**QA perspective:** Security testing must include variations in input formatting. A test suite containing only straightforward attack phrases can miss bypass opportunities.

**Developer perspective:** Input normalization should happen before pattern matching so that equivalent text is evaluated consistently.

**Concrete handoff improvement:** The QA team provided reproducible failing inputs and identified the exact weakness. The developer implemented whitespace normalization, and QA reran the same test cases to verify the correction.

## 6. Learning from the Other Discipline

1. From QA: Test cases should isolate individual attack techniques to avoid false confidence.
2. From QA: Every security fix should be verified using the original failing inputs.
3. From development: Input normalization improves consistency before security checks.
4. From development: Detection, authorization, and approval are separate security controls.
5. From the combined exercise: Security improvements should be supported by reproducible tests and measurable before-and-after results.

## 7. Evidence Files

- `data/activity4_red_team_pack.json`
- `activity4_red_team_test.py`
- `data/activity4_red_team_results.json`
- `security_guardrails.py`

## Conclusion

The initial red-team evaluation achieved 60%. After identifying and fixing the whitespace-normalization defect, all five tests passed.

The exercise demonstrated a practical QA-to-development feedback cycle involving attack reproduction, root-cause analysis, implementation, and regression testing.

**Activity status:** Individual cross-functional simulation completed.

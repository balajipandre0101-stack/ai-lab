# Day 16 – Activity 2: Agent Evaluation

## Objective
Evaluate the Day 14 IT Helpdesk Agent for tool selection, argument accuracy, execution trajectories, task success and regression detection.

## 1. Trajectory Evaluation

Two requests were evaluated:
- Check ticket 1042.
- Reset password.

Results:
- Strict-order matching: 2/2
- Unordered matching: 2/2
- Tool selection: 2/2
- Argument accuracy: 2/2

## 2. Five-Case Evaluation

Five scenarios were tested:
- Valid ticket lookup.
- Missing ticket lookup.
- Ticket creation.
- Password reset.
- Unsupported request.

Tool selection accuracy: 100%  
Argument accuracy: 100%

## 3. Fifteen-Task Evaluation

| Metric | Result |
|---|---:|
| Task success | 15/15 (100%) |
| Tool selection | 15/15 (100%) |
| Argument accuracy | 15/15 (100%) |
| Combined tool-call accuracy | 15/15 (100%) |
| Average execution steps | 0.87 |
| Average execution latency | 0.000782 seconds |
| Estimated model/API cost | $0.00 |

The agent is rule-based and does not make LLM or external API calls. Local compute cost is not included.

## 4. Regression Check

The current evaluation was compared with the saved baseline.

- Metrics checked: 5
- Regressions detected: 0
- Overall status: PASS

## 5. Observation

The agent performed consistently on the defined test cases. However, ticket creation currently uses generic issue and category values, and password reset uses a hardcoded username. These limitations should be considered when evaluating real-world task quality.

## Evidence Files

- `data/agent_trajectory_results.json`
- `data/agent_five_case_results.json`
- `data/agent_15_task_results.json`
- `data/agent_15_task_baseline.json`
- `data/agent_regression_results.json`

**Activity 2 status: Complete**
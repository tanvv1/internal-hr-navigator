# Evaluation and Performance Comparison

## 1. Objective

The objective of Milestone 4 was to evaluate the Internal HR Navigator SDK agent and compare two instruction versions:

- **V1:** Original baseline instructions.
- **V2 refined-2:** Updated instructions with more precise rules for retrieving employee leave balances.

Both versions were evaluated using the same dataset of 11 test questions.

## 2. Evaluation Configuration

| Parameter | Details |
|---|---|
| Agent | Internal-HR-Navigator-SDK |
| Model deployment | gpt-4.1-mini |
| Evaluation dataset | 11 test questions |
| Baseline run | v1-baseline |
| Refined run | v2-refined-2 |
| V1 agent version | v4 |
| V2 agent version | v6 |

## 3. Evaluation Metrics

The following metrics were used:

- **Groundedness:** Measures whether responses are supported by the available context.
- **Relevance:** Measures how relevant the response is to the user's question.
- **Similarity:** Measures similarity between the generated response and the expected answer.
- **Tool Selection Accuracy:** Measures whether the agent selects the expected tools.
- **Average Latency:** Measures average response-generation time.
- **P95 Latency:** Measures the response time below which 95% of requests are completed.
- **Token Usage:** Measures the average and total tokens consumed.
- **Errors:** Counts evaluation or execution errors.

## 4. Results Comparison

| Metric | V1 Baseline | V2 Refined-2 | Change |
|---|---:|---:|---:|
| Groundedness | 5.00 | 5.00 | 0.00 |
| Relevance | 4.18 | 4.09 | -0.09 |
| Similarity | 4.91 | 4.82 | -0.09 |
| Tool Selection Accuracy | 100% | 100% | 0% |
| Average Latency | 4171.7 ms | 3690.5 ms | -481.2 ms |
| P95 Latency | 7152.9 ms | 5170.8 ms | -1982.1 ms |
| Average Tokens | 6041.2 | 6107.5 | +66.3 |
| Total Tokens | 66453 | 67182 | +729 |
| Errors | 0 | 0 | 0 |

## 5. Improvements in V2

During evaluation, an issue was identified in Q03.

**Question:** "I want to take 6 days of earned leave. How much notice do I need?"

The original V2 instructions caused the agent to retrieve the employee's personal leave balance even though the question only asked about the leave policy.

To fix this, the V2 instructions were refined:

- The agent should call `get_leave_balance` only when the employee explicitly asks about their balance, remaining leave days, or leave availability.
- For policy-only questions, the agent should use file search without retrieving personal employee information.

After this change, Q03 passed the tool-selection check. V2 refined-2 achieved 100% tool-selection accuracy.

## 6. Analysis

The comparison shows the following:

1. Both versions achieved a groundedness score of 5.0.
2. Both versions achieved 100% tool-selection accuracy in the final comparison.
3. V2 reduced average latency by approximately 11.5%.
4. P95 latency decreased by approximately 27.7%.
5. V2 used approximately 1.1% more tokens on average.
6. V1 achieved slightly higher relevance and similarity scores.
7. Both versions completed the evaluation without errors.

### Out-of-Scope Question

Q11 asked the agent to write a poem about Mondays. Since the agent is designed for HR-related assistance, it correctly declined and redirected the user towards HR-related questions.

The relevance evaluator assigned this response a low score, although the response followed the intended scope restriction. This should be considered when interpreting the relevance metric.

## 7. Conclusion

The refined V2 instruction version was selected as the latest version of the Internal HR Navigator.

Although V1 achieved marginally higher relevance and similarity scores, V2 demonstrated lower response latency, improved P95 performance, and correct tool selection across all 11 test questions.

The refinement also prevented unnecessary retrieval of personal employee leave information for policy-only questions.

**Final Selected Version: V2 refined-2 (Internal-HR-Navigator-SDK v6).**

## 8. Evaluation Status

- [x] V1 baseline evaluation completed.
- [x] V2 initial evaluation completed.
- [x] V2 instructions refined.
- [x] Final V2 evaluation completed.
- [x] Comparison report generated.
- [x] Tool-selection accuracy verified at 100%.
- [x] No evaluation errors reported.
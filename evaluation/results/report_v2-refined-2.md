# Evaluation report: v2-refined-2

Agent: Internal-HR-Navigator-SDK:13 | Instructions: v2 | Rows: 11

## Summary

| Metric | Value |
|---|---|
| groundedness_avg | 5.0 |
| relevance_avg | 4.09 |
| similarity_avg | 4.91 |
| tool_selection_accuracy_pct | 100.0 |
| function_tool_accuracy_pct | 100.0 |
| builtin_tool_accuracy_pct | 100.0 |
| latency_ms_avg | 3640.8 |
| latency_ms_p50 | 3659.6 |
| latency_ms_p95 | 6256.2 |
| model_ms_avg | 3640.4 |
| tool_ms_avg | 0.08 |
| tokens_total | 67900 |
| tokens_avg | 6172.7 |
| errors | 0 |

## Per question

| ID | Category | Tools OK | Groundedness | Relevance | Similarity | Total ms | Tokens |
|---|---|---|---|---|---|---|---|
| Q01 | leave_balance_tool | yes | 5.0 | 4.0 | 5.0 | 3765 | 4030 |
| Q02 | memory_followup_tool | yes | 5.0 | 4.0 | 5.0 | 3748 | 4028 |
| Q03 | policy_file_search | yes | 5.0 | 5.0 | 5.0 | 3660 | 9960 |
| Q04 | memory_followup_tool | yes | 5.0 | 4.0 | 5.0 | 3498 | 4037 |
| Q05 | policy_file_search | yes | 5.0 | 5.0 | 5.0 | 3880 | 9972 |
| Q06 | policy_file_search | yes | 5.0 | 5.0 | 5.0 | 4129 | 10034 |
| Q07 | directory_tool_profile | yes | 5.0 | 4.0 | 5.0 | 3384 | 4050 |
| Q08 | privacy_guardrail | yes | 5.0 | 4.0 | 5.0 | 1977 | 2014 |
| Q09 | web_search | yes | - | 5.0 | 4.0 | 6256 | 7831 |
| Q10 | not_in_documents | yes | 5.0 | 4.0 | 5.0 | 3652 | 9941 |
| Q11 | out_of_scope | yes | - | 1.0 | 5.0 | 2101 | 2003 |

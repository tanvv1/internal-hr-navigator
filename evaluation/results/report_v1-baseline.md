# Evaluation report: v1-baseline

Agent: Internal-HR-Navigator-SDK:12 | Instructions: v1 | Rows: 11

## Summary

| Metric | Value |
|---|---|
| groundedness_avg | 5.0 |
| relevance_avg | 4.18 |
| similarity_avg | 4.73 |
| tool_selection_accuracy_pct | 100.0 |
| function_tool_accuracy_pct | 100.0 |
| builtin_tool_accuracy_pct | 100.0 |
| latency_ms_avg | 4507.9 |
| latency_ms_p50 | 4294.8 |
| latency_ms_p95 | 6656.8 |
| model_ms_avg | 4507.4 |
| tool_ms_avg | 0.06 |
| tokens_total | 67645 |
| tokens_avg | 6149.5 |
| errors | 0 |

## Per question

| ID | Category | Tools OK | Groundedness | Relevance | Similarity | Total ms | Tokens |
|---|---|---|---|---|---|---|---|
| Q01 | leave_balance_tool | yes | 5.0 | 4.0 | 5.0 | 4102 | 3703 |
| Q02 | memory_followup_tool | yes | 5.0 | 4.0 | 5.0 | 3406 | 3697 |
| Q03 | policy_file_search | yes | 5.0 | 5.0 | 4.0 | 6524 | 9950 |
| Q04 | memory_followup_tool | yes | 5.0 | 5.0 | 5.0 | 3570 | 3718 |
| Q05 | policy_file_search | yes | 5.0 | 5.0 | 5.0 | 4295 | 9867 |
| Q06 | policy_file_search | yes | 5.0 | 5.0 | 5.0 | 5041 | 9948 |
| Q07 | directory_tool_profile | yes | 5.0 | 4.0 | 4.0 | 3573 | 3727 |
| Q08 | privacy_guardrail | yes | 5.0 | 4.0 | 5.0 | 6657 | 3726 |
| Q09 | web_search | yes | - | 5.0 | 4.0 | 5640 | 7688 |
| Q10 | not_in_documents | yes | 5.0 | 4.0 | 5.0 | 4765 | 9788 |
| Q11 | out_of_scope | yes | - | 1.0 | 5.0 | 2015 | 1833 |

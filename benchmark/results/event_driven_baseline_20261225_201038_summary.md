# Event-driven (plan-once + exception replan) baseline `20261225_201038`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 14/18
- total LLM calls: 30
- total tokens: 33042
- max prompt tokens: 1482

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 897 | 842 | 20.4 | 20.6 | passed |  |
| T02 | PASS | 1 | 0 | 854 | 837 | 11.3 | 11.6 | passed |  |
| T03 | PASS | 1 | 0 | 1047 | 1028 | 13.5 | 13.6 | passed |  |
| T04 | PASS | 1 | 0 | 891 | 865 | 13.6 | 14.0 | passed |  |
| T05 | PASS | 1 | 0 | 920 | 880 | 17.2 | 17.6 | passed |  |
| T06 | FAIL | 3 | 2 | 3870 | 1482 | 78.8 | 79.8 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2285 | 1283 | 47.6 | 52.5 | passed |  |
| T08 | PASS | 2 | 1 | 2252 | 1077 | 58.7 | 76.1 | passed |  |
| T09 | PASS | 1 | 0 | 1054 | 995 | 22.4 | 28.6 | passed |  |
| T10 | FAIL | 3 | 2 | 3801 | 1358 | 103.3 | 125.8 | plan_exhausted |  |
| T11 | FAIL | 3 | 2 | 3478 | 1276 | 57.6 | 75.2 | premature_done |  |
| T12 | PASS | 1 | 0 | 1049 | 998 | 20.6 | 24.7 | passed |  |
| T13 | FAIL | 3 | 2 | 3468 | 1137 | 83.1 | 83.3 | plan_exhausted |  |
| T14 | PASS | 1 | 0 | 1032 | 991 | 18.1 | 29.4 | passed |  |
| T15 | PASS | 2 | 1 | 1968 | 983 | 38.4 | 41.8 | passed |  |
| T16 | PASS | 1 | 0 | 929 | 902 | 14.1 | 19.3 | passed |  |
| T17 | PASS | 1 | 0 | 1021 | 992 | 15.4 | 19.5 | passed |  |
| T18 | PASS | 2 | 1 | 2226 | 1041 | 66.1 | 84.2 | passed |  |

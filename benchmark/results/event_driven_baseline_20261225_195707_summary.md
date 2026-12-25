# Event-driven (plan-once + exception replan) baseline `20261225_195707`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 14/18
- total LLM calls: 28
- total tokens: 30602
- max prompt tokens: 1482

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 897 | 842 | 13.5 | 13.7 | passed |  |
| T02 | PASS | 1 | 0 | 854 | 837 | 6.9 | 7.2 | passed |  |
| T03 | PASS | 1 | 0 | 1047 | 1028 | 8.3 | 8.4 | passed |  |
| T04 | PASS | 1 | 0 | 891 | 865 | 8.6 | 9.0 | passed |  |
| T05 | PASS | 1 | 0 | 920 | 880 | 11.0 | 11.4 | passed |  |
| T06 | FAIL | 3 | 2 | 3870 | 1482 | 51.0 | 51.9 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2285 | 1283 | 31.0 | 35.8 | passed |  |
| T08 | PASS | 2 | 1 | 2252 | 1077 | 39.5 | 51.9 | passed |  |
| T09 | PASS | 1 | 0 | 1054 | 995 | 15.0 | 21.2 | passed |  |
| T10 | FAIL | 3 | 2 | 3801 | 1358 | 69.3 | 92.1 | plan_exhausted |  |
| T11 | FAIL | 1 | 0 | 1038 | 1002 | 11.1 | 16.2 | done |  |
| T12 | PASS | 1 | 0 | 1049 | 998 | 13.6 | 17.8 | passed |  |
| T13 | FAIL | 3 | 2 | 3468 | 1137 | 55.9 | 56.2 | plan_exhausted |  |
| T14 | PASS | 1 | 0 | 1032 | 991 | 11.9 | 23.0 | passed |  |
| T15 | PASS | 2 | 1 | 1968 | 983 | 25.3 | 28.7 | passed |  |
| T16 | PASS | 1 | 0 | 929 | 902 | 9.0 | 14.1 | passed |  |
| T17 | PASS | 1 | 0 | 1021 | 992 | 9.8 | 12.9 | passed |  |
| T18 | PASS | 2 | 1 | 2226 | 1041 | 44.4 | 62.6 | passed |  |

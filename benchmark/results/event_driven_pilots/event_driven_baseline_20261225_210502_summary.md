# Event-driven (plan-once + exception replan) baseline `20261225_210502`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 13/18
- total LLM calls: 26
- total tokens: 28893
- max prompt tokens: 1365

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 961 | 897 | 13.8 | 13.9 | passed |  |
| T02 | PASS | 1 | 0 | 909 | 892 | 6.4 | 6.7 | passed |  |
| T03 | PASS | 1 | 0 | 1102 | 1083 | 7.6 | 7.7 | passed |  |
| T04 | PASS | 1 | 0 | 942 | 920 | 7.4 | 7.7 | passed |  |
| T05 | PASS | 2 | 1 | 2210 | 1187 | 22.9 | 23.9 | passed |  |
| T06 | FAIL | 2 | 1 | 2447 | 1365 | 32.5 | 33.4 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2473 | 1348 | 39.3 | 45.4 | passed |  |
| T08 | PASS | 2 | 1 | 2336 | 1132 | 32.3 | 44.4 | passed |  |
| T09 | FAIL | 2 | 1 | 2417 | 1238 | 30.0 | 36.3 | max_plan_rounds |  |
| T10 | PASS | 1 | 0 | 1021 | 950 | 15.2 | 22.5 | passed |  |
| T11 | FAIL | 2 | 1 | 2230 | 1104 | 20.2 | 33.6 | premature_done |  |
| T12 | PASS | 1 | 0 | 1104 | 1053 | 12.5 | 16.7 | passed |  |
| T13 | PASS | 1 | 0 | 1094 | 1048 | 11.7 | 17.9 | passed |  |
| T14 | FAIL | 2 | 1 | 2339 | 1138 | 33.9 | 43.8 | plan_exhausted |  |
| T15 | FAIL | 2 | 1 | 2127 | 1113 | 19.9 | 27.3 | max_plan_rounds |  |
| T16 | PASS | 1 | 0 | 984 | 957 | 8.1 | 13.3 | passed |  |
| T17 | PASS | 1 | 0 | 1076 | 1047 | 8.9 | 13.1 | passed |  |
| T18 | PASS | 1 | 0 | 1121 | 1034 | 18.0 | 36.3 | passed |  |

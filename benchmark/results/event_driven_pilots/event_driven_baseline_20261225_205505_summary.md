# Event-driven (plan-once + exception replan) baseline `20261225_205505`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 11/18
- total LLM calls: 26
- total tokens: 30139
- max prompt tokens: 1294

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 1019 | 962 | 21.9 | 22.1 | passed |  |
| T02 | PASS | 1 | 0 | 974 | 957 | 12.0 | 12.3 | passed |  |
| T03 | PASS | 1 | 0 | 1167 | 1148 | 14.4 | 14.5 | passed |  |
| T04 | PASS | 1 | 0 | 1028 | 985 | 18.4 | 18.6 | passed |  |
| T05 | PASS | 2 | 1 | 2340 | 1252 | 40.3 | 41.3 | passed |  |
| T06 | FAIL | 2 | 1 | 2371 | 1259 | 42.0 | 43.5 | max_plan_rounds |  |
| T07 | FAIL | 2 | 1 | 2598 | 1294 | 81.5 | 82.1 | plan_exhausted |  |
| T08 | FAIL | 2 | 1 | 2414 | 1197 | 38.5 | 44.3 | max_plan_rounds |  |
| T09 | PASS | 1 | 0 | 1174 | 1115 | 14.2 | 14.9 | passed |  |
| T10 | PASS | 1 | 0 | 1030 | 1015 | 6.6 | 7.3 | passed |  |
| T11 | FAIL | 2 | 1 | 2433 | 1258 | 18.1 | 18.7 | plan_exhausted |  |
| T12 | PASS | 1 | 0 | 1169 | 1118 | 12.9 | 13.4 | passed |  |
| T13 | PASS | 1 | 0 | 1155 | 1113 | 11.3 | 12.0 | passed |  |
| T14 | FAIL | 2 | 1 | 2499 | 1203 | 39.3 | 39.8 | plan_exhausted |  |
| T15 | FAIL | 2 | 1 | 2174 | 1103 | 18.5 | 23.8 | max_plan_rounds |  |
| T16 | PASS | 1 | 0 | 1049 | 1022 | 8.6 | 9.2 | passed |  |
| T17 | PASS | 1 | 0 | 1141 | 1112 | 9.3 | 9.7 | passed |  |
| T18 | FAIL | 2 | 1 | 2404 | 1176 | 30.2 | 31.5 | max_plan_rounds |  |

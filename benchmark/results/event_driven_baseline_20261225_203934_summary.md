# Event-driven (plan-once + exception replan) baseline `20261225_203934`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 15/18
- total LLM calls: 25
- total tokens: 26716
- max prompt tokens: 1341

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 909 | 873 | 16.0 | 16.2 | passed |  |
| T02 | PASS | 1 | 0 | 885 | 868 | 11.4 | 11.7 | passed |  |
| T03 | PASS | 1 | 0 | 1078 | 1059 | 13.7 | 13.8 | passed |  |
| T04 | PASS | 1 | 0 | 918 | 896 | 13.0 | 13.3 | passed |  |
| T05 | PASS | 2 | 1 | 2162 | 1163 | 38.5 | 39.5 | passed |  |
| T06 | FAIL | 2 | 1 | 2399 | 1341 | 53.1 | 53.9 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2382 | 1314 | 55.7 | 60.5 | passed |  |
| T08 | PASS | 2 | 1 | 2237 | 1108 | 40.4 | 57.8 | passed |  |
| T09 | PASS | 1 | 0 | 1085 | 1026 | 22.6 | 28.8 | passed |  |
| T10 | FAIL | 2 | 1 | 2129 | 1106 | 40.1 | 56.5 | plan_exhausted |  |
| T11 | FAIL | 2 | 1 | 2182 | 1080 | 34.5 | 47.9 | premature_done |  |
| T12 | PASS | 1 | 0 | 1065 | 1029 | 17.2 | 21.4 | passed |  |
| T13 | PASS | 1 | 0 | 1070 | 1024 | 19.6 | 25.7 | passed |  |
| T14 | PASS | 1 | 0 | 1063 | 1022 | 18.4 | 30.6 | passed |  |
| T15 | PASS | 2 | 1 | 2059 | 1014 | 45.7 | 49.1 | passed |  |
| T16 | PASS | 1 | 0 | 960 | 933 | 14.3 | 19.5 | passed |  |
| T17 | PASS | 1 | 0 | 1052 | 1023 | 15.6 | 19.8 | passed |  |
| T18 | PASS | 1 | 0 | 1081 | 1010 | 25.4 | 31.6 | passed |  |

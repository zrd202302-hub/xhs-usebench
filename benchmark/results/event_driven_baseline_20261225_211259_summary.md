# Event-driven (plan-once + exception replan) baseline `20261225_211259`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 15/18
- total LLM calls: 25
- total tokens: 26716
- max prompt tokens: 1341

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 909 | 873 | 9.2 | 9.4 | passed |  |
| T02 | PASS | 1 | 0 | 885 | 868 | 6.2 | 6.5 | passed |  |
| T03 | PASS | 1 | 0 | 1078 | 1059 | 7.4 | 7.5 | passed |  |
| T04 | PASS | 1 | 0 | 918 | 896 | 7.1 | 7.4 | passed |  |
| T05 | PASS | 2 | 1 | 2162 | 1163 | 22.1 | 23.2 | passed |  |
| T06 | FAIL | 2 | 1 | 2399 | 1341 | 31.6 | 32.5 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2382 | 1314 | 33.2 | 38.1 | passed |  |
| T08 | PASS | 2 | 1 | 2237 | 1108 | 23.7 | 36.0 | passed |  |
| T09 | PASS | 1 | 0 | 1085 | 1026 | 13.4 | 19.6 | passed |  |
| T10 | FAIL | 2 | 1 | 2129 | 1106 | 23.7 | 40.2 | plan_exhausted |  |
| T11 | FAIL | 2 | 1 | 2182 | 1080 | 20.1 | 33.5 | premature_done |  |
| T12 | PASS | 1 | 0 | 1065 | 1029 | 10.2 | 14.4 | passed |  |
| T13 | PASS | 1 | 0 | 1070 | 1024 | 11.8 | 18.0 | passed |  |
| T14 | PASS | 1 | 0 | 1063 | 1022 | 10.8 | 23.1 | passed |  |
| T15 | PASS | 2 | 1 | 2059 | 1014 | 27.6 | 31.1 | passed |  |
| T16 | PASS | 1 | 0 | 960 | 933 | 8.1 | 14.3 | passed |  |
| T17 | PASS | 1 | 0 | 1052 | 1023 | 8.8 | 13.0 | passed |  |
| T18 | PASS | 1 | 0 | 1081 | 1010 | 15.3 | 21.5 | passed |  |

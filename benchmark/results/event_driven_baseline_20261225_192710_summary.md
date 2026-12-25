# Event-driven (plan-once + exception replan) baseline `20261225_192710`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 13/18
- total LLM calls: 29
- total tokens: 32193
- max prompt tokens: 1482

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 897 | 842 | 13.3 | 13.5 | passed |  |
| T02 | PASS | 1 | 0 | 854 | 837 | 6.8 | 7.1 | passed |  |
| T03 | PASS | 1 | 0 | 1047 | 1028 | 8.2 | 8.3 | passed |  |
| T04 | PASS | 1 | 0 | 891 | 865 | 8.6 | 8.9 | passed |  |
| T05 | PASS | 1 | 0 | 920 | 880 | 11.0 | 11.3 | passed |  |
| T06 | FAIL | 3 | 2 | 3870 | 1482 | 51.1 | 52.0 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2285 | 1283 | 31.0 | 35.8 | passed |  |
| T08 | FAIL | 3 | 2 | 3843 | 1172 | 114.9 | 123.3 | plan_exhausted |  |
| T09 | PASS | 1 | 0 | 1054 | 995 | 14.9 | 21.0 | passed |  |
| T10 | FAIL | 3 | 2 | 3801 | 1358 | 69.7 | 92.2 | plan_exhausted |  |
| T11 | FAIL | 1 | 0 | 1038 | 1002 | 10.9 | 16.1 | done |  |
| T12 | PASS | 1 | 0 | 1049 | 998 | 13.5 | 17.6 | passed |  |
| T13 | FAIL | 3 | 2 | 3468 | 1137 | 55.2 | 55.4 | plan_exhausted |  |
| T14 | PASS | 1 | 0 | 1032 | 991 | 11.8 | 23.0 | passed |  |
| T15 | PASS | 2 | 1 | 1968 | 983 | 25.2 | 28.5 | passed |  |
| T16 | PASS | 1 | 0 | 929 | 902 | 8.9 | 14.1 | passed |  |
| T17 | PASS | 1 | 0 | 1021 | 992 | 9.7 | 12.9 | passed |  |
| T18 | PASS | 2 | 1 | 2226 | 1041 | 45.0 | 62.5 | passed |  |

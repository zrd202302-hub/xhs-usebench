# Event-driven (plan-once + exception replan) baseline `20261225_194449`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 13/18
- total LLM calls: 29
- total tokens: 32193
- max prompt tokens: 1482

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 897 | 842 | 13.5 | 13.6 | passed |  |
| T02 | PASS | 1 | 0 | 854 | 837 | 7.0 | 7.2 | passed |  |
| T03 | PASS | 1 | 0 | 1047 | 1028 | 8.2 | 8.3 | passed |  |
| T04 | PASS | 1 | 0 | 891 | 865 | 8.7 | 9.0 | passed |  |
| T05 | PASS | 1 | 0 | 920 | 880 | 11.1 | 11.5 | passed |  |
| T06 | FAIL | 3 | 2 | 3870 | 1482 | 51.0 | 52.0 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2285 | 1283 | 31.0 | 34.8 | passed |  |
| T08 | FAIL | 3 | 2 | 3843 | 1172 | 115.8 | 123.0 | plan_exhausted |  |
| T09 | PASS | 1 | 0 | 1054 | 995 | 14.9 | 21.1 | passed |  |
| T10 | FAIL | 3 | 2 | 3801 | 1358 | 69.7 | 92.3 | plan_exhausted |  |
| T11 | FAIL | 1 | 0 | 1038 | 1002 | 11.1 | 16.3 | done |  |
| T12 | PASS | 1 | 0 | 1049 | 998 | 13.6 | 17.8 | passed |  |
| T13 | FAIL | 3 | 2 | 3468 | 1137 | 55.7 | 56.0 | plan_exhausted |  |
| T14 | PASS | 1 | 0 | 1032 | 991 | 11.8 | 23.1 | passed |  |
| T15 | PASS | 2 | 1 | 1968 | 983 | 25.5 | 28.9 | passed |  |
| T16 | PASS | 1 | 0 | 929 | 902 | 9.1 | 14.3 | passed |  |
| T17 | PASS | 1 | 0 | 1021 | 992 | 9.8 | 12.9 | passed |  |
| T18 | PASS | 2 | 1 | 2226 | 1041 | 45.2 | 63.4 | passed |  |

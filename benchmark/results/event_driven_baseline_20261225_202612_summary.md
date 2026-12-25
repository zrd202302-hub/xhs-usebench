# Event-driven (plan-once + exception replan) baseline `20261225_202612`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 14/18
- total LLM calls: 26
- total tokens: 27559
- max prompt tokens: 1310

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 897 | 842 | 20.2 | 20.4 | passed |  |
| T02 | PASS | 1 | 0 | 854 | 837 | 11.1 | 11.4 | passed |  |
| T03 | PASS | 1 | 0 | 1047 | 1028 | 13.2 | 13.3 | passed |  |
| T04 | PASS | 1 | 0 | 891 | 865 | 13.6 | 13.9 | passed |  |
| T05 | PASS | 1 | 0 | 920 | 880 | 16.9 | 17.3 | passed |  |
| T06 | FAIL | 2 | 1 | 2337 | 1310 | 52.7 | 53.5 | max_plan_rounds |  |
| T07 | PASS | 2 | 1 | 2285 | 1283 | 47.2 | 51.0 | passed |  |
| T08 | PASS | 2 | 1 | 2252 | 1077 | 56.8 | 73.8 | passed |  |
| T09 | PASS | 1 | 0 | 1054 | 995 | 21.0 | 27.2 | passed |  |
| T10 | FAIL | 2 | 1 | 2371 | 1242 | 68.9 | 85.5 | plan_exhausted |  |
| T11 | FAIL | 2 | 1 | 2161 | 1080 | 36.5 | 49.9 | premature_done |  |
| T12 | PASS | 1 | 0 | 1049 | 998 | 20.6 | 24.7 | passed |  |
| T13 | FAIL | 2 | 1 | 2265 | 1105 | 57.6 | 57.8 | plan_exhausted |  |
| T14 | PASS | 1 | 0 | 1032 | 991 | 18.2 | 30.5 | passed |  |
| T15 | PASS | 2 | 1 | 1968 | 983 | 38.3 | 41.7 | passed |  |
| T16 | PASS | 1 | 0 | 929 | 902 | 14.1 | 19.3 | passed |  |
| T17 | PASS | 1 | 0 | 1021 | 992 | 15.5 | 19.6 | passed |  |
| T18 | PASS | 2 | 1 | 2226 | 1041 | 65.7 | 83.9 | passed |  |

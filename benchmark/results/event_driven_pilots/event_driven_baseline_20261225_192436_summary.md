# Event-driven (plan-once + exception replan) baseline `20261225_192436`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 7/8
- total LLM calls: 11
- total tokens: 11517
- max prompt tokens: 1482

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 0 | 897 | 842 | 13.5 | 13.7 | passed |  |
| T02 | PASS | 1 | 0 | 854 | 837 | 6.9 | 7.2 | passed |  |
| T03 | PASS | 1 | 0 | 1047 | 1028 | 8.2 | 8.3 | passed |  |
| T05 | PASS | 1 | 0 | 920 | 880 | 11.0 | 11.4 | passed |  |
| T06 | FAIL | 3 | 2 | 3870 | 1482 | 50.7 | 51.7 | max_plan_rounds |  |
| T14 | PASS | 1 | 0 | 1032 | 991 | 11.8 | 12.6 | passed |  |
| T15 | PASS | 2 | 1 | 1968 | 983 | 25.2 | 25.6 | passed |  |
| T16 | PASS | 1 | 0 | 929 | 902 | 8.9 | 9.4 | passed |  |

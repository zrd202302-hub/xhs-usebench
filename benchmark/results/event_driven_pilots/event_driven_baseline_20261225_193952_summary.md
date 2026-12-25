# Event-driven (plan-once + exception replan) baseline `20261225_193952`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 0/5
- total LLM calls: 15
- total tokens: 20528
- max prompt tokens: 1602

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T06 | FAIL | 3 | 2 | 4145 | 1492 | 50.8 | 52.4 | max_plan_rounds |  |
| T08 | FAIL | 3 | 2 | 4010 | 1338 | 61.2 | 64.2 | max_plan_rounds |  |
| T10 | FAIL | 3 | 2 | 4342 | 1602 | 57.8 | 73.5 | max_plan_rounds |  |
| T11 | FAIL | 3 | 2 | 3861 | 1372 | 37.2 | 38.7 | max_plan_rounds |  |
| T13 | FAIL | 3 | 2 | 4170 | 1507 | 45.6 | 46.1 | max_plan_rounds |  |

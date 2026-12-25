# Event-driven (plan-once + exception replan) baseline `20261225_205049`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 1/3
- total LLM calls: 5
- total tokens: 6085
- max prompt tokens: 1428

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T06 | FAIL | 2 | 1 | 2547 | 1428 | 48.4 | 49.7 | max_plan_rounds |  |
| T10 | PASS | 1 | 0 | 1034 | 1013 | 13.6 | 14.3 | passed |  |
| T11 | FAIL | 2 | 1 | 2504 | 1258 | 50.1 | 56.7 | max_plan_rounds |  |

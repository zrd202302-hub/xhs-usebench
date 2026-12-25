# Event-driven (plan-once + exception replan) baseline `20261225_210329`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 0/1
- total LLM calls: 2
- total tokens: 2501
- max prompt tokens: 1355

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T10 | FAIL | 2 | 1 | 2501 | 1355 | 40.8 | 46.4 | plan_exhausted |  |

# Event-driven (plan-once + exception replan) baseline `20261225_200828`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 0/1
- total LLM calls: 3
- total tokens: 3478
- max prompt tokens: 1276

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T11 | FAIL | 3 | 2 | 3478 | 1276 | 56.1 | 58.1 | premature_done |  |

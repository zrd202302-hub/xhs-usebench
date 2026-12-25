# Event-driven (plan-once + exception replan) baseline `20261225_200716`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 0/1
- total LLM calls: 3
- total tokens: 3583
- max prompt tokens: 1340

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T11 | FAIL | 3 | 2 | 3583 | 1340 | 51.6 | 53.9 | premature_done |  |

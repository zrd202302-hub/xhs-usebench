# Event-driven (plan-once + exception replan) baseline `20261225_195609`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 1/1
- total LLM calls: 2
- total tokens: 2252
- max prompt tokens: 1077

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T08 | PASS | 2 | 1 | 2252 | 1077 | 39.4 | 43.1 | passed |  |

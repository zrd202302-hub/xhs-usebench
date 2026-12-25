# Event-driven (plan-once + exception replan) baseline `20261225_205326`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 0/2
- total LLM calls: 4
- total tokens: 4804
- max prompt tokens: 1259

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T06 | FAIL | 2 | 1 | 2371 | 1259 | 44.5 | 45.9 | max_plan_rounds |  |
| T11 | FAIL | 2 | 1 | 2433 | 1258 | 33.0 | 33.6 | plan_exhausted |  |

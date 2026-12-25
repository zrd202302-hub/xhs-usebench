# Event-driven (plan-once + exception replan) baseline `20261225_210434`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 1/1
- total LLM calls: 1
- total tokens: 1021
- max prompt tokens: 950

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T10 | PASS | 1 | 0 | 1021 | 950 | 15.1 | 15.8 | passed |  |

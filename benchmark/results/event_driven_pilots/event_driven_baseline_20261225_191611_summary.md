# Event-driven (plan-once + exception replan) baseline `20261225_191611`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 1/1
- total LLM calls: 1
- total tokens: 882
- max prompt tokens: 840

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T09 | PASS | 1 | 0 | 882 | 840 | 11.2 | 11.7 | passed |  |

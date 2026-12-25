# Event-driven (plan-once + exception replan) baseline `20261225_215556`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 2
- passed: 3/7
- total LLM calls: 14
- total tokens: 15747
- max prompt tokens: 1312

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| H01 | FAIL | 2 | 1 | 2257 | 1294 | 19.9 | 20.3 | max_plan_rounds |  |
| H02 | PASS | 2 | 1 | 2277 | 1121 | 27.0 | 30.2 | passed |  |
| H03 | FAIL | 2 | 1 | 2284 | 1216 | 31.1 | 32.9 | plan_exhausted |  |
| H04 | PASS | 2 | 1 | 2339 | 1186 | 29.0 | 30.2 | passed |  |
| H05 | FAIL | 2 | 1 | 2223 | 1077 | 27.3 | 27.4 | max_plan_rounds |  |
| H06 | FAIL | 2 | 1 | 2287 | 1312 | 21.8 | 22.3 | max_plan_rounds |  |
| H07 | PASS | 2 | 1 | 2080 | 1138 | 15.9 | 16.3 | max_plan_rounds |  |

# Local LLM baseline `20261225_184039`

- model: Qwen2.5-1.5B-Instruct+state_feedback (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 12
- passed: 0/1
- total tokens: 15926
- total llm rounds: 12
- max prompt tokens: 1413

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T09 | FAIL | 12 | 15926 | 1413 | 179.8 | 181.2 | max_steps |  |

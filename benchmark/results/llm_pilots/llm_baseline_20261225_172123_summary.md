# Local LLM baseline `20261225_172123`

- model: Qwen2.5-1.5B-Instruct (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 10
- passed: 0/1
- total tokens: 9008
- total llm rounds: 10
- max prompt tokens: 943

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T04 | FAIL | 10 | 9008 | 943 | 69.0 | 69.6 | max_steps |  |

# Local LLM baseline `20261225_172721`

- model: Qwen2.5-1.5B-Instruct (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 10
- passed: 0/2
- total tokens: 24276
- total llm rounds: 20
- max prompt tokens: 1280

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T08 | FAIL | 10 | 12150 | 1274 | 78.6 | 81.8 | max_steps |  |
| T09 | FAIL | 10 | 12126 | 1280 | 86.3 | 87.3 | max_steps |  |

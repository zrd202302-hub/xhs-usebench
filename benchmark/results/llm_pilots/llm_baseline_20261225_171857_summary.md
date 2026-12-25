# Local LLM baseline `20261225_171857`

- model: Qwen2.5-1.5B-Instruct (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 10
- passed: 0/1
- total tokens: 3711
- total llm rounds: 5
- max prompt tokens: 797

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T04 | FAIL | 5 | 3711 | 797 | 28.7 | 29.3 | invalid_action | unknown action type |

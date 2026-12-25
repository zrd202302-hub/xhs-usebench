# Local LLM baseline `20261225_184358`

- model: Qwen2.5-1.5B-Instruct+state_feedback (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 12
- passed: 0/4
- total tokens: 56093
- total llm rounds: 48
- max prompt tokens: 1467

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T05 | FAIL | 12 | 12633 | 1186 | 139.4 | 140.4 | max_steps |  |
| T11 | FAIL | 12 | 15342 | 1467 | 90.6 | 93.8 | max_steps |  |
| T14 | FAIL | 12 | 15654 | 1384 | 95.6 | 97.0 | max_steps |  |
| T16 | FAIL | 12 | 12464 | 1066 | 77.3 | 77.7 | max_steps |  |

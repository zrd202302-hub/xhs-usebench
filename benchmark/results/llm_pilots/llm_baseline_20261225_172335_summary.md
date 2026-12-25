# Local LLM baseline `20261225_172335`

- model: Qwen2.5-1.5B-Instruct (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 10
- passed: 2/4
- total tokens: 27997
- total llm rounds: 25
- max prompt tokens: 1483

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 768 | 757 | 5.4 | 5.6 | passed_before_done |  |
| T08 | FAIL | 10 | 11011 | 1184 | 73.2 | 74.3 | max_steps |  |
| T09 | FAIL | 10 | 12527 | 1483 | 89.6 | 90.0 | max_steps |  |
| T15 | PASS | 4 | 3691 | 953 | 26.1 | 26.6 | passed_before_done |  |

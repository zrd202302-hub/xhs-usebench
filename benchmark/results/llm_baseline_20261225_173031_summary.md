# Local LLM baseline `20261225_173031`

- model: Qwen2.5-1.5B-Instruct (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 12
- passed: 6/18
- total tokens: 184202
- total llm rounds: 162
- max prompt tokens: 1493

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T01 | PASS | 1 | 801 | 790 | 5.7 | 5.9 | passed_before_done |  |
| T02 | PASS | 2 | 1609 | 802 | 11.3 | 11.5 | passed_before_done |  |
| T03 | PASS | 1 | 1005 | 993 | 6.7 | 6.9 | passed_before_done |  |
| T04 | PASS | 3 | 2789 | 955 | 18.5 | 18.8 | passed_before_done |  |
| T05 | FAIL | 12 | 11759 | 1169 | 75.1 | 76.3 | max_steps |  |
| T06 | FAIL | 12 | 13055 | 1425 | 77.1 | 78.1 | max_steps |  |
| T07 | FAIL | 12 | 11645 | 1116 | 69.4 | 70.8 | max_steps |  |
| T08 | FAIL | 12 | 14752 | 1289 | 84.7 | 87.9 | max_steps |  |
| T09 | FAIL | 12 | 14734 | 1295 | 93.7 | 95.0 | max_steps |  |
| T10 | FAIL | 12 | 12820 | 1264 | 81.5 | 82.3 | max_steps |  |
| T11 | FAIL | 12 | 14462 | 1237 | 91.6 | 92.4 | max_steps |  |
| T12 | FAIL | 12 | 14915 | 1310 | 104.2 | 105.6 | max_steps |  |
| T13 | FAIL | 12 | 15565 | 1493 | 108.2 | 133.9 | max_steps |  |
| T14 | FAIL | 12 | 14637 | 1323 | 92.5 | 103.5 | max_steps |  |
| T15 | PASS | 4 | 3823 | 986 | 24.9 | 25.4 | passed_before_done |  |
| T16 | FAIL | 12 | 11783 | 1363 | 74.4 | 75.9 | max_steps |  |
| T17 | FAIL | 12 | 15729 | 1455 | 98.5 | 124.3 | max_steps |  |
| T18 | PASS | 7 | 8319 | 1342 | 56.0 | 61.6 | passed_before_done |  |

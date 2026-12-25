# Local LLM baseline `20261225_172046`

- model: Qwen2.5-1.5B-Instruct (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 10
- passed: 0/1
- total tokens: 1758
- total llm rounds: 2
- max prompt tokens: 924

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T04 | FAIL | 2 | 1758 | 924 | 12.9 | 13.1 | exception | Error: Locator.fill: Error: Element is not an <input>, <textarea>, <select> or [contenteditable] and does not have a role allowing [aria-readonly]
Call log:
  - waiting for locator("[data-agent-ref=\"e6\"]")
    - locator resolved to <h1 data-agent-ref="e6">搜索对标</h1>
    - fill("AI工具")
  - attempting fill action
    - waiting for element to be visible, enabled and editable
 |

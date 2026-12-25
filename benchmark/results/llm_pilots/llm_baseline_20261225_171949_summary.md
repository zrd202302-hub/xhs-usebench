# Local LLM baseline `20261225_171949`

- model: Qwen2.5-1.5B-Instruct (CPU, float32, max_new_tokens=96, no fine-tune)
- max_steps: 10
- passed: 0/1
- total tokens: 3840
- total llm rounds: 5
- max prompt tokens: 824

| task | result | steps | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---|---|
| T04 | FAIL | 5 | 3840 | 824 | 28.3 | 28.8 | exception | Error: Locator.fill: Error: Element is not an <input>, <textarea> or [contenteditable] element
Call log:
  - waiting for locator("[data-agent-ref=\"e8\"]")
    - locator resolved to <select name="type" id="search-type" data-agent-ref="e8" data-testid="search-type">…</select>
    - fill("AI工具")
  - attempting fill action
    - waiting for element to be visible, enabled and editable
 |

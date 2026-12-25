# Event-driven (plan-once + exception replan) baseline `20261225_191638`

- model: Qwen2.5-1.5B-Instruct-event (CPU, float32, no fine-tune; max_new_tokens=320)
- max planner calls per task: 3
- passed: 6/18
- total LLM calls: 29
- total tokens: 26996
- max prompt tokens: 1425

| task | result | LLM calls | wakes | tokens | prompt_max | generation_s | duration_s | stop | error |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| T01 | FAIL | 1 | 0 | 742 | 687 | 12.5 | 12.6 | parse_error | unparseable plan |
| T02 | FAIL | 1 | 0 | 692 | 682 | 5.0 | 5.0 | parse_error | unparseable plan |
| T03 | FAIL | 1 | 0 | 898 | 873 | 8.5 | 8.6 | parse_error | unparseable plan |
| T04 | PASS | 1 | 0 | 765 | 710 | 12.7 | 13.0 | passed |  |
| T05 | FAIL | 3 | 2 | 3548 | 1425 | 65.5 | 67.5 | max_plan_rounds |  |
| T06 | FAIL | 3 | 2 | 2916 | 1134 | 57.8 | 58.5 | max_plan_rounds |  |
| T07 | FAIL | 1 | 0 | 850 | 727 | 24.1 | 24.1 | parse_error | unparseable plan |
| T08 | FAIL | 1 | 0 | 901 | 849 | 12.8 | 12.9 | parse_error | unparseable plan |
| T09 | PASS | 1 | 0 | 882 | 840 | 11.2 | 11.7 | passed |  |
| T10 | PASS | 2 | 1 | 1886 | 998 | 33.6 | 34.6 | passed |  |
| T11 | FAIL | 3 | 2 | 3028 | 1091 | 46.3 | 48.4 | max_plan_rounds |  |
| T12 | FAIL | 1 | 0 | 894 | 843 | 12.7 | 12.7 | parse_error | unparseable plan |
| T13 | PASS | 2 | 1 | 1919 | 934 | 33.5 | 35.1 | passed |  |
| T14 | FAIL | 3 | 2 | 2955 | 1002 | 45.4 | 46.7 | plan_exhausted |  |
| T15 | FAIL | 1 | 0 | 754 | 735 | 6.8 | 6.8 | parse_error | unparseable plan |
| T16 | FAIL | 2 | 1 | 1611 | 797 | 18.8 | 18.8 | parse_error | unparseable plan |
| T17 | PASS | 1 | 0 | 866 | 837 | 9.0 | 9.4 | passed |  |
| T18 | PASS | 1 | 0 | 889 | 824 | 15.0 | 15.5 | passed |  |

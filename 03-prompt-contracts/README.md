# Phần 3: Prompt Contracts, JSON Schema & Regression Test

> Bài 4: Prompt contracts, JSON schema và regression test cho LLM

Định nghĩa prompt contract theo use case, ép output theo schema, xây bộ test tránh drift.

## Cấu trúc

```
03-prompt-contracts/
├── contracts/
│   └── action_item_extraction_v1.json   # Prompt contract
├── schemas/
│   └── action_items_schema.json         # JSON Schema cho output
├── tests/
│   ├── test_suite.yaml                  # Test cases
│   └── test_contracts.py                # pytest runner
└── prompt_runner.py                     # Chạy prompt + validate
```

## Chạy test

```bash
pytest tests/ -v
```

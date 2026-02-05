---
description: Run all quality checks (Linter + Tests)
---
# Quality Checks

This workflow runs all code quality checks used in the CI/CD pipeline.

// turbo
1. Run linting and tests:
```bash
python -m ruff check . && python -m pytest
```

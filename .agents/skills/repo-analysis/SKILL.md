---
name: repo-analysis
description: >
  Repository analysis: framework detection, language, test runner, and edit-point discovery.
  Use when the agent must understand an existing codebase before generating code.
triggers:
  - repo analysis
  - repository analysis
  - framework detection
  - language detection
  - package manager
  - relevant files
  - codebase analysis
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Repo Analysis Skill

## Rules

- Detect framework, language, test framework, and package manager before generating code.
- Prefer static fallback behavior when LLM analysis returns invalid JSON.
- Keep analysis output structured and machine-consumable (JSON with stable keys).
- Include likely edit points and implementation notes when they are inferable.
- Never hallucinate file paths — only include files confirmed to exist.

## Analysis output schema

```json
{
  "language": "python",
  "framework": "flask",
  "test_framework": "pytest",
  "package_manager": "pip",
  "entry_point": "app.py",
  "config_files": ["requirements.txt", "pyproject.toml"],
  "relevant_files": ["app.py", "models.py", "extensions.py"],
  "likely_edit_points": ["app.py: add new route", "models.py: add new model"],
  "implementation_notes": "Uses app factory pattern in app.py"
}
```

## Detection heuristics

| Signal | Framework |
|--------|-----------|
| `from flask import Flask` | Flask |
| `from django.db import models` | Django |
| `from fastapi import FastAPI` | FastAPI |
| `express()` in `.js` file | Express.js |
| `package.json` with `"next"` | Next.js |
| `go.mod` present | Go |
| `Cargo.toml` present | Rust |

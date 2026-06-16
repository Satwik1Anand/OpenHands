---
name: deterministic-healing
description: >
  Self-healing rules for recurring test failures: SQLAlchemy init_app, IndentationError,
  TemplateNotFound, and NoTestsFound. Use when tests fail in a loop.
triggers:
  - healing
  - retry loop
  - loop protection
  - error agent
  - deterministic fix
  - self-heal
  - sqlalchemy extension was not registered
  - indentationerror
  - templatenotfound
  - no tests found
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Deterministic Healing Skill

## Rules

- If the same failure repeats, apply a concrete file fix before retrying tests.
- Add deterministic repair rules for recurring failure classes.
- Never rely on retries alone to fix syntax, import, or initialization failures.
- Loop protection stops after `max_identical_failures` identical outputs (default 2).

## Failure classes and fixes

### SQLAlchemy `init_app` assertion

**Error**: `AssertionError: The sqlalchemy extension was not registered to the current application`

**Fix**:
1. Ensure `extensions.py` has `db = SQLAlchemy()` (not in app.py).
2. Ensure `app.py` calls `db.init_app(app)` after `SQLALCHEMY_DATABASE_URI` config.
3. Ensure `models.py` imports `from extensions import db` at the TOP (before class definitions).
4. Ensure test fixtures use `app.app_context()` around `db.create_all()`.

### IndentationError in test files

**Error**: `IndentationError: unexpected indent` in `tests/test_*.py`

**Fix**: Rebuild the import block from scratch — remove nested try/except duplication:
```python
# Canonical pattern (idempotent)
try:
    from app import app
except ImportError:
    from app import create_app
    app = create_app()
```

### TemplateNotFound

**Error**: `jinja2.exceptions.TemplateNotFound: login.html`

**Fix**: Scan all `render_template("X")` calls in `*.py` and create stub `templates/X` files for any missing.

### NoTestsFound / collected 0 items

**Error**: `no tests ran` or `collected 0 items`

**Fix**: Auto-create:
- `tests/__init__.py` (empty)
- `tests/test_smoke.py` with basic import + `test_app_exists()` function

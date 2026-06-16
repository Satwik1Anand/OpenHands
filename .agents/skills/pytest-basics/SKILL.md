---
name: pytest-basics
description: >
  pytest test file layout, naming conventions, and smoke test scaffolding.
  Use when tests are needed but none exist, or test collection fails.
triggers:
  - pytest
  - tests
  - test
  - failing
  - assertion
  - no tests found
  - collected 0 items
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# pytest Basics Skill

## Rules

- Test files must be named `tests/test_*.py`.
- Test functions must be named `test_*`.
- Keep tests deterministic and independent — no shared mutable state.
- Add at least one smoke test if feature scope is unclear.
- Always create `tests/__init__.py` (empty) so pytest treats the directory as a package.

## Minimum viable scaffold

```
tests/
  __init__.py     # empty — required
  test_smoke.py   # basic import + app health check
```

```python
# tests/test_smoke.py
try:
    from app import app as _app
except ImportError:
    from app import create_app
    _app = create_app()

def test_app_exists():
    assert _app is not None

def test_home_page():
    client = _app.test_client()
    response = client.get("/")
    assert response.status_code in (200, 302)
```

## Fixture pattern for database apps

```python
# tests/conftest.py
import pytest
from app import create_app
from extensions import db as _db

@pytest.fixture(scope="function")
def app():
    application = create_app()
    application.config.update({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with application.app_context():
        _db.create_all()
        yield application
        _db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
```

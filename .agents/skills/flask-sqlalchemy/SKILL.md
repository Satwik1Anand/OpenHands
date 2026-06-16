---
name: flask-sqlalchemy
description: >
  Flask-SQLAlchemy database setup with init_app pattern, model definition,
  and test isolation. Use when the application needs a database with ORM models.
triggers:
  - sqlalchemy
  - flask-sqlalchemy
  - database
  - model
  - db
  - sqlite
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Flask-SQLAlchemy Skill

## Rules

- Define `db = SQLAlchemy()` in `extensions.py` — never in `app.py` or `models.py`.
- Call `db.init_app(app)` inside `create_app()` after configuring `SQLALCHEMY_DATABASE_URI`.
- Never create another `SQLAlchemy()` instance in `models.py`.
- Call `db.create_all()` inside an `app.app_context()` block.
- In tests, use `app.app_context()` around `create_all()` and `drop_all()`.

## Critical: model imports

```python
# models.py — CORRECT
from extensions import db   # always import from extensions, not app

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
```

## Critical: test isolation

```python
# conftest.py
import pytest
from app import create_app
from extensions import db as _db

@pytest.fixture
def app():
    application = create_app()
    application.config["TESTING"] = True
    application.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with application.app_context():
        _db.create_all()
        yield application
        _db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
```

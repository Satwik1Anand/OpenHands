---
name: dependency-compatibility
description: >
  Manages pip requirements.txt with compatible Flask/SQLAlchemy/Werkzeug versions.
  Use when dependency version conflicts, install failures, or import errors occur.
triggers:
  - requirements
  - dependency
  - version conflict
  - flask version
  - werkzeug
  - sqlalchemy version
  - install fails
  - pip install
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Dependency Compatibility Skill

## Rules

- Keep Flask, Werkzeug, SQLAlchemy, and Flask-SQLAlchemy versions mutually compatible.
- Prefer bounded ranges over hard pinned old versions unless a specific version is required.
- Always include `pytest` and `pytest-flask` (if using Flask test helpers) in requirements.
- If install fails, relax the conflicting pin and retry install.
- Never mix `Flask<2.0` with `Werkzeug>=2.1` — they are incompatible.

## Recommended compatible set (Flask 3.x stack)

```
Flask>=3.0.0,<4.0
Werkzeug>=3.0.0,<4.0
SQLAlchemy>=2.0.0,<3.0
Flask-SQLAlchemy>=3.1.0,<4.0
Flask-Login>=0.6.3,<1.0
Werkzeug>=3.0.0
pytest>=7.4.0
pytest-flask>=1.3.0
```

## Recommended compatible set (Flask 2.x stack, safer for legacy)

```
Flask>=2.3.0,<3.0
Werkzeug>=2.3.0,<3.0
SQLAlchemy>=1.4.0,<2.1
Flask-SQLAlchemy>=3.0.0,<3.2
Flask-Login>=0.6.2
pytest>=7.4.0
```

## Conflict diagnosis

| Error | Likely cause | Fix |
|-------|-------------|-----|
| `ImportError: cannot import name 'url_quote'` | Werkzeug>=2.1 with old Flask | Upgrade Flask or downgrade Werkzeug |
| `AttributeError: 'scoped_session'` | SQLAlchemy 2.x with old Flask-SQLAlchemy | Upgrade Flask-SQLAlchemy to >=3.0 |
| `TypeError: argument of type 'dict' is not iterable` | Pydantic v2 with old library | Pin pydantic<2.0 or upgrade lib |

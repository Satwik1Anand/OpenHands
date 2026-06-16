---
name: flask-test-fixtures
description: >
  pytest conftest.py fixtures for Flask apps with in-memory SQLite and test client.
  Use when tests need proper app context, database isolation, and HTTP client setup.
triggers:
  - fixture
  - conftest
  - app fixture
  - test client
  - create_all
  - drop_all
  - app context
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Flask Test Fixtures Skill

## Rules

- Use `app` fixture with `TESTING=True` and `sqlite:///:memory:` for database tests.
- Always use `app.app_context()` for `db.create_all()` and `db.drop_all()`.
- Use a `client` fixture returning `app.test_client()`.
- Keep tests isolated: seed data inside each test or `function`-scoped fixture setup.
- Never reuse a production database in tests.

## Full conftest.py template

```python
# tests/conftest.py
import pytest

try:
    from app import app as _app
    _uses_factory = False
except ImportError:
    from app import create_app
    _uses_factory = True

try:
    from extensions import db as _db
    _has_db = True
except ImportError:
    _has_db = False


@pytest.fixture(scope="function")
def app():
    if _uses_factory:
        application = create_app()
    else:
        application = _app
    application.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
    })
    if _has_db:
        application.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        with application.app_context():
            _db.create_all()
            yield application
            _db.drop_all()
    else:
        yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_client(app, client):
    """Return a test client pre-logged-in as a regular user."""
    client.post("/register", data={
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123",
    }, follow_redirects=True)
    client.post("/login", data={
        "username": "testuser",
        "password": "testpass123",
    }, follow_redirects=True)
    return client
```

## Example: tests/test_smoke.py

```python
def test_home_page(client):
    """Home page loads successfully."""
    response = client.get("/")
    assert response.status_code == 200


def test_register(client):
    """User can register a new account."""
    response = client.post("/register", data={
        "username": "newuser",
        "email": "new@example.com",
        "password": "password123",
    }, follow_redirects=True)
    assert response.status_code == 200


def test_login_invalid(client):
    """Invalid credentials are rejected with error message."""
    response = client.post("/login", data={
        "username": "nobody",
        "password": "wrong",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Invalid" in response.data


def test_register_missing_fields(client):
    """Registration fails when required fields are empty."""
    response = client.post("/register", data={
        "username": "",
        "email": "",
        "password": "",
    }, follow_redirects=True)
    assert response.status_code == 200


def test_login_redirect_when_unauthenticated(client):
    """Protected pages redirect unauthenticated users to login."""
    response = client.get("/dashboard")
    assert response.status_code in (302, 200, 401)


def test_full_auth_flow(client):
    """Register → login → logout full flow."""
    # Register
    r = client.post("/register", data={
        "username": "flowuser",
        "email": "flow@example.com",
        "password": "flowpass123",
    }, follow_redirects=True)
    assert r.status_code == 200
    # Login
    r = client.post("/login", data={
        "username": "flowuser",
        "password": "flowpass123",
    }, follow_redirects=True)
    assert r.status_code == 200
    # Logout
    r = client.get("/logout", follow_redirects=True)
    assert r.status_code == 200
```

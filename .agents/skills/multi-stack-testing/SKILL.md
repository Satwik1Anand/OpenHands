---
name: multi-stack-testing
description: >
  Test command selection and execution for Python, JavaScript, Go, Rust, and Java projects.
  Use when determining how to run tests or when test collection/execution fails.
triggers:
  - pytest
  - jest
  - go test
  - cargo test
  - maven test
  - gradle test
  - no tests found
  - test runner
  - run tests
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Multi-Stack Testing Skill

## Rules

- Select test commands from detected project type — never assume Python/pytest.
- Scope test execution to the workspace root.
- Disable host-level pytest plugin interference with `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`.
- If no tests exist for ANY stack, generate at least one minimal smoke test.
- Always capture both stdout and stderr from test runs.

## Test command by stack

| Stack | Detection signal | Test command |
|-------|-----------------|--------------|
| Python/pytest | `pytest.ini`, `pyproject.toml [tool.pytest]`, `tests/` dir | `python -m pytest tests/ -v` |
| Python/unittest | No pytest config, `test_*.py` files | `python -m unittest discover tests/` |
| Node.js/Jest | `package.json` with `"jest"` | `npx jest --forceExit` |
| Node.js/Mocha | `package.json` with `"mocha"` | `npx mocha` |
| Go | `go.mod` present | `go test ./...` |
| Rust | `Cargo.toml` present | `cargo test` |
| Java/Maven | `pom.xml` present | `mvn test -q` |
| Java/Gradle | `build.gradle` present | `./gradlew test` |

## Python test environment

```python
env = {
    **os.environ,
    "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    "PYTHONPATH": workspace_dir,
}
result = subprocess.run(
    [python_executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
    cwd=workspace_dir,
    capture_output=True,
    text=True,
    env=env,
)
```

## Minimum smoke test (Python)

```python
# tests/test_smoke.py
try:
    from app import app
except ImportError:
    from app import create_app
    app = create_app()

def test_app_exists():
    assert app is not None

def test_home_returns_ok_or_redirect():
    client = app.test_client()
    r = client.get("/")
    assert r.status_code in (200, 302)
```

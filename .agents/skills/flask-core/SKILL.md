---
name: flask-core
description: >
  Flask app factory pattern with blueprints, extensions.py, and Jinja2 templates.
  Use when building Flask web applications with routing, template rendering, and navbar/layout.
triggers:
  - flask
  - home page
  - navbar
  - hero
  - footer
  - responsive
  - template
  - jinja
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Flask Core Skill

## Rules

- Use an app factory named `create_app` when possible.
- Keep all extensions in `extensions.py`, including `db` and `login_manager`.
- Register blueprints inside `create_app` before first request handling.
- Use `render_template` with files under `templates/`.
- Ensure routes exist for all links rendered in templates.

## File Layout

```
app.py          # create_app() factory
extensions.py   # db = SQLAlchemy(), login_manager = LoginManager()
models.py       # ORM models — import db from extensions
templates/
  base.html     # navbar, layout wrapper
  index.html    # home page extending base.html
```

## Example: app.py

```python
from flask import Flask, render_template, flash, redirect, url_for, request
from extensions import db, login_manager
import logging

logging.basicConfig(level=logging.INFO)

def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "change-me-in-production"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def index():
        """Home page."""
        return render_template("index.html")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.error("Server error: %s", e)
        return render_template("500.html"), 500

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
```

## Example: extensions.py

```python
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message_category = "warning"

@login_manager.user_loader
def load_user(user_id):
    from models import User
    return db.session.get(User, int(user_id))
```

## Example: templates/base.html

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}App{% endblock %}</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
<nav class="navbar navbar-expand-lg navbar-dark bg-dark">
  <div class="container">
    <a class="navbar-brand" href="{{ url_for('index') }}">MyApp</a>
  </div>
</nav>
<div class="container mt-4">
  {% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
      {% for category, message in messages %}
        <div class="alert alert-{{ 'danger' if category == 'error' else category }} alert-dismissible fade show">
          {{ message }}
          <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
      {% endfor %}
    {% endif %}
  {% endwith %}
  {% block content %}{% endblock %}
</div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
```

---
name: user-roles
description: >
  Role-based access control (RBAC) for Flask apps with admin and user roles.
  Use when the feature requires different permission levels, admin views, or protected actions.
triggers:
  - roles
  - role
  - admin
  - authorization
  - permissions
  - access control
  - rbac
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# User Roles Skill

## Rules

- Add `role` field on the User model (default `"user"`; valid values: `"user"`, `"admin"`).
- Add explicit role checks for admin-only routes — never rely on hidden UI buttons.
- Return HTTP 403 or redirect to home for unauthorized access.
- Use a reusable decorator or helper for role enforcement.

## Role guard decorator

```python
from functools import wraps
from flask import abort
from flask_login import current_user

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated
```

## Usage on admin routes

```python
@app.route("/admin")
@login_required
@admin_required
def admin_panel():
    return render_template("admin.html")
```

## Handling 403 in templates

```python
# app.py
@app.errorhandler(403)
def forbidden(e):
    return render_template("403.html"), 403
```

```html
<!-- templates/403.html -->
{% extends "base.html" %}
{% block content %}
<div class="container mt-5 text-center">
  <h2>Access Denied</h2>
  <p>You do not have permission to view this page.</p>
  <a href="/" class="btn btn-primary">Go Home</a>
</div>
{% endblock %}
```

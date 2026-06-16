---
name: template-coverage
description: >
  Ensures all render_template() calls have matching HTML files in templates/.
  Use when TemplateNotFound errors occur or when routes render templates that may be missing.
triggers:
  - template not found
  - render_template
  - jinja2
  - templates
  - templatenotfound
  - home.html
  - login.html
  - index.html
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Template Coverage Skill

## Rules

- Every `render_template("filename.html")` target must exist as `templates/filename.html`.
- Keep template names consistent with route handlers (e.g., `login` route → `login.html`).
- For auth flows, always create `templates/login.html` and `templates/register.html`.
- Include visible text expected by tests (e.g., `<h1>Login</h1>`, form fields).
- All templates must `{% extends "base.html" %}` when a base layout exists.

## Required templates for common patterns

| Route | Template | Minimum content |
|-------|----------|-----------------|
| `/` | `index.html` | Hero section, links to login/register |
| `/login` | `login.html` | Username + password form, POST to `/login` |
| `/register` | `register.html` | Username + email + password form |
| `/dashboard` | `dashboard.html` | Greeting with `current_user.username` |
| `/admin` | `admin.html` | Admin panel heading |

## Minimal login.html

```html
{% extends "base.html" %}
{% block title %}Login{% endblock %}
{% block content %}
<div class="container mt-5">
  <h1>Login</h1>
  {% with messages = get_flashed_messages() %}
  {% if messages %}<div class="alert alert-danger">{{ messages[0] }}</div>{% endif %}
  {% endwith %}
  <form method="POST">
    <div class="mb-3">
      <label>Username</label>
      <input type="text" name="username" class="form-control" required>
    </div>
    <div class="mb-3">
      <label>Password</label>
      <input type="password" name="password" class="form-control" required>
    </div>
    <button type="submit" class="btn btn-primary">Login</button>
    <a href="/register">Register</a>
  </form>
</div>
{% endblock %}
```

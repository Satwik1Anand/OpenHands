---
name: html-ui-home
description: >
  Responsive Bootstrap home page with navbar, hero section, and footer.
  Use when the feature includes a modern landing page or UI layout requirement.
triggers:
  - modern home page
  - navbar
  - hero section
  - footer
  - responsive ui
  - bootstrap
  - landing page
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# HTML UI Home Skill

## Rules

- Build semantic structure: `<header>/<nav>`, `<main>`/hero, `<footer>`.
- Include viewport meta tag: `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- Make layout responsive using Bootstrap grid or CSS media queries.
- Ensure contrast and keyboard-reachable links/buttons.
- Use Bootstrap CDN unless a local CSS file is specified.

## Minimal base.html template

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}App{% endblock %}</title>
  <link rel="stylesheet"
        href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
</head>
<body>
<nav class="navbar navbar-expand-lg navbar-dark bg-dark">
  <div class="container">
    <a class="navbar-brand" href="/">MyApp</a>
    <div class="collapse navbar-collapse">
      <ul class="navbar-nav ms-auto">
        <li class="nav-item"><a class="nav-link" href="/">Home</a></li>
        {% if current_user.is_authenticated %}
        <li class="nav-item"><a class="nav-link" href="/dashboard">Dashboard</a></li>
        <li class="nav-item"><a class="nav-link" href="/logout">Logout</a></li>
        {% else %}
        <li class="nav-item"><a class="nav-link" href="/login">Login</a></li>
        <li class="nav-item"><a class="nav-link" href="/register">Register</a></li>
        {% endif %}
      </ul>
    </div>
  </div>
</nav>
<main>{% block content %}{% endblock %}</main>
<footer class="bg-dark text-light text-center py-3 mt-auto">
  <p>&copy; 2024 MyApp</p>
</footer>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
```

## Hero section (index.html)

```html
{% extends "base.html" %}
{% block content %}
<section class="hero bg-primary text-white text-center py-5">
  <div class="container">
    <h1 class="display-4">Welcome</h1>
    <p class="lead">Get started today.</p>
    <a href="/register" class="btn btn-light btn-lg">Sign Up</a>
  </div>
</section>
{% endblock %}
```

---
name: blog-app-patterns
description: >
  Blog application architecture: post CRUD, auth, dashboard, user roles, and test coverage.
  Use when building blog or content-management features with Flask.
triggers:
  - blog
  - dashboard
  - posts
  - comments
  - register
  - login
  - user dashboard
  - admin post
  - content management
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Blog App Patterns Skill

## Rules

- Blog apps must have clear separation between auth, content, and dashboard routes.
- Include tests for: auth flow, post create/read, protected actions.
- Ensure templates exist for: home, login, register, dashboard, post list, and post detail.
- Role-based actions (publish, delete, admin editing) must be explicitly guarded with `@admin_required`.
- Post model must have at minimum: `id`, `title`, `body`, `author_id`, `created_at`.

## Recommended route structure

```
GET  /               → index.html       (public: list recent posts)
GET  /post/<id>      → post.html        (public: view single post)
GET  /dashboard      → dashboard.html   (login required: user's posts)
POST /post/new       → redirect         (login required: create post)
POST /post/<id>/edit → redirect         (login required, own post or admin)
POST /post/<id>/delete → redirect       (admin only)
GET  /register       → register.html    (public)
POST /register       → redirect to login
GET  /login          → login.html       (public)
POST /login          → redirect to dashboard
GET  /logout         → redirect to login (login required)
GET  /admin          → admin.html       (admin role required)
```

## Post model

```python
from extensions import db
from datetime import datetime

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    published = db.Column(db.Boolean, default=False)
    author = db.relationship("User", backref="posts")
```

## Test coverage checklist

- `test_register_creates_user` — POST /register → user exists in DB
- `test_login_valid` — POST /login → session set, redirect to dashboard
- `test_login_invalid` — POST /login bad password → flash message
- `test_create_post_requires_login` — GET /post/new redirects to login
- `test_admin_access_denied_for_user` — GET /admin → 403 for non-admin
- `test_home_lists_posts` — GET / → 200, post titles visible

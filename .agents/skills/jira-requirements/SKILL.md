---
name: jira-requirements
description: >
  Parsing Jira stories into structured requirements with acceptance criteria and technical hints.
  Use when extracting requirements from a Jira story or free-text prompt.
triggers:
  - jira
  - story
  - acceptance criteria
  - requirement extraction
  - prompt parsing
  - user story
  - at-
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Jira Requirements Skill

## Rules

- Convert prompts and Jira issues into structured requirements with clear acceptance criteria.
- Keep titles concise and implementation-focused (verb + noun, e.g., "Add user authentication").
- Include technical hints and testing requirements in structured output.
- When data is incomplete, still return valid structured JSON rather than partial prose.
- Acceptance criteria should be testable, not aspirational.

## Output schema

```json
{
  "title": "Add user authentication with role-based access",
  "requirements": [
    "Users can register with username, email, and password",
    "Users can log in and receive a session cookie",
    "Admin users can access /admin; regular users get 403",
    "Passwords are stored as hashes, never plaintext"
  ],
  "acceptance_criteria": [
    "POST /register creates a user and redirects to login",
    "POST /login with valid credentials sets session and redirects to dashboard",
    "GET /admin returns 200 for admin role, 403 for user role",
    "All 4 auth routes have passing tests"
  ],
  "technical_hints": [
    "Use Flask-Login for session management",
    "Store password_hash on User model using werkzeug.security",
    "Use sqlite:///:memory: for test isolation"
  ],
  "testing_requirements": [
    "Test register, login, logout flows",
    "Test 403 on admin route for non-admin users"
  ]
}
```

## Extraction prompt template

```
Extract structured requirements from this user story:
---
{story_text}
---
Respond ONLY with valid JSON matching this schema: {schema}
Do not include markdown fences or explanation.
```

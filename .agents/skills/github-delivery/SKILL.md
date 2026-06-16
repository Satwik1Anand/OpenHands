---
name: github-delivery
description: >
  Git operations for the autonomous agent: branch, commit, push, and pull request creation.
  Use when delivering code changes to GitHub after successful tests.
triggers:
  - github
  - pull request
  - commit
  - push
  - labels
  - branch
  - git ops
  - pr
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# GitHub Delivery Skill

## Rules

- Stage and commit only after all tests pass (validation gate must succeed).
- Use stable branch naming derived from story or prompt identifier.
- PR bodies must include: requirements summary, acceptance criteria, files changed, and test results.
- Handle already-existing PR branches gracefully — pull and reuse rather than failing.
- Never force-push to the main/master branch.

## Branch naming convention

```
feature/{story-id}-{slug}          # e.g., feature/AT-42-add-auth
fix/{story-id}-{slug}              # e.g., fix/AT-42-sqlalchemy-init
```

## Commit message format

```
feat(AT-42): add user authentication with Flask-Login

- Add User model with password hashing
- Add login/register/logout routes
- Add conftest.py with sqlite:///:memory: fixtures
- All 8 tests pass
```

## PR body template

```markdown
## Summary
{requirements_summary}

## Acceptance Criteria
{acceptance_criteria}

## Files Changed
{file_list}

## Test Results
```
{test_output_snippet}
```

## Story
Closes {story_id}
```

## Error handling

```python
try:
    repo.git.push("origin", branch_name)
except git.GitCommandError as e:
    if "already exists" in str(e):
        repo.git.push("origin", branch_name, force_with_lease=True)
    else:
        raise
```

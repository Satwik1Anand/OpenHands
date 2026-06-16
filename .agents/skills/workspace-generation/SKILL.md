---
name: workspace-generation
description: >
  Workspace directory management for generated projects: file writing, directory creation,
  and safe workspace reuse. Use when generating project files in a workspace folder.
triggers:
  - workspace
  - generated project
  - generated files
  - clone
  - feature branch
  - demo_openhands
  - write files
  - workspace path
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Workspace Generation Skill

## Rules

- All generated files must be written inside the active workspace path.
- Create missing directories before writing generated files (`os.makedirs(parent, exist_ok=True)`).
- Preserve repository root structure — do not invent unrelated nested project layouts.
- When reusing a workspace is unsafe, fall back to a fresh timestamped path.
- Never write files outside the designated workspace directory.

## File writing pattern

```python
from pathlib import Path

def write_generated_file(workspace: str, rel_path: str, content: str) -> Path:
    target = Path(workspace) / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target
```

## Workspace naming convention

```
workspace/
  {StoryID}_{Timestamp}/    # e.g., AT-42_20260615_143000/
    app.py
    extensions.py
    models.py
    requirements.txt
    templates/
    tests/
```

## Safe workspace reuse

```python
def get_workspace_path(base: str, story_id: str, reuse: bool = False) -> str:
    import os, time
    if reuse:
        existing = [d for d in os.listdir(base) if d.startswith(story_id)]
        if existing:
            return os.path.join(base, sorted(existing)[-1])
    ts = time.strftime("%Y%m%d_%H%M%S")
    path = os.path.join(base, f"{story_id}_{ts}")
    os.makedirs(path, exist_ok=True)
    return path
```

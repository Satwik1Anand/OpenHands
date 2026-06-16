---
name: prompt-contracts
description: >
  LLM prompt output contracts: JSON schema for design steps and FILE blocks for generation.
  Use when prompt output is unparseable, JSON is malformed, or file blocks are missing.
triggers:
  - prompt builder
  - implementation prompt
  - design prompt
  - json output
  - structured output
  - file blocks
  - parse error
  - malformed json
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Prompt Contracts Skill

## Rules

- Prompts must specify exact output contracts when the downstream parser expects a fixed format.
- For design steps, require strict JSON objects with stable keys.
- For file generation steps, require explicit `### FILE: path/to/file` delimiters.
- Include testing and dependency requirements in the generation prompt, not only feature requirements.
- Never ask LLM to "output markdown" when the parser expects raw JSON.

## Solution design contract (JSON)

Prompt instruction:
```
Respond ONLY with a valid JSON object. Do not include markdown code fences.
Required keys: "files", "architecture", "dependencies", "test_strategy"

Example:
{
  "files": ["app.py", "extensions.py", "models.py", "templates/index.html"],
  "architecture": "Flask app factory with SQLAlchemy and Jinja2 templates",
  "dependencies": ["Flask>=3.0", "Flask-SQLAlchemy>=3.1", "pytest>=7.4"],
  "test_strategy": "pytest with sqlite:///:memory: fixtures"
}
```

## Code generation contract (FILE blocks)

Prompt instruction:
```
Output ONLY the file contents. Use this exact format for each file:

### FILE: relative/path/to/file.py
<complete file content here>
### END FILE

Do not add explanations between files. Include every file listed in the plan.
```

## Parser robustness

```python
import json, re

def parse_json_safe(text: str) -> dict:
    # strip markdown fences
    text = re.sub(r"```json\s*|\s*```", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # find first { ... } block
        m = re.search(r"\{.*\}", text, re.DOTALL)
        if m:
            return json.loads(m.group())
        return {}
```

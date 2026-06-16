---
name: autonomous-workflow
description: >
  Orchestrator workflow stages, state machine, and agent architecture for the autonomous dev agent.
  Use when designing pipeline changes, retry logic, or new orchestration steps.
triggers:
  - autonomous dev agent
  - orchestrator
  - workflow
  - retries
  - healing
  - agent architecture
  - pipeline
  - step
metadata:
  author: autonomous-dev-agent
  version: "1.0"
---

# Autonomous Workflow Skill

## Workflow Stages (in order)

1. **JIRA_FETCH** — Fetch story title, description, acceptance criteria
2. **REPO_CLONE** — Clone and branch the target repository
3. **REPO_ANALYSIS** — Detect framework, language, test runner, edit points
4. **REQUIREMENTS** — Parse structured requirements from story + hints
5. **SOLUTION_DESIGN** — Generate file plan, architecture decisions
6. **CODE_GENERATION** — LLM generates all files in `### FILE: path` blocks
7. **SAFETY_NET** — Deterministic fixers run unconditionally after generation
8. **TESTING** — Run tests; capture output for error agent
9. **RETRY_LOOP** — Up to 3 retries: classify error → apply fix → retest
10. **IMPACT_ANALYSIS** — Assess diff impact, flag regressions
11. **VALIDATION** — Final test pass gate
12. **GIT_DELIVERY** — Commit, push, open PR
13. **REPORT** — Log final state and cost

## Rules

- Respect the workflow stages — never skip from prompt to code.
- Preserve structured state transitions in `OrchestratorState`.
- When changing agent behavior, prefer deterministic local fixes over retry-only approaches.
- Avoid hidden coupling between orchestrator, prompt builder, code generator, and test runner.
- Log each step start and end with timing and status.

## State object conventions

```python
state = {
    "status": "RUNNING" | "COMPLETE" | "FAILED",
    "current_step": "CODE_GENERATION",
    "workspace": "/path/to/workspace",
    "requirements": {...},
    "test_results": {"passed": True, "output": "..."},
    "pr_url": "https://github.com/...",
}
```



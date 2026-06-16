# Autonomous Dev Agent Report

## 1. Project Purpose

The Autonomous Dev Agent is a Python-based software engineering automation system that takes either a Jira story or a natural-language prompt and drives the full delivery loop: understand requirements, inspect the repository, generate code, run tests, fix failures, commit changes, and open a GitHub pull request.

This project exists to reduce the manual handoff between product requirements and engineering execution. Instead of using separate tools for requirement reading, repo analysis, code generation, testing, and GitHub operations, this repository combines them into one orchestrated workflow.

## 2. High-Level Architecture

The system is built around one central controller, several specialized agents, and a markdown-driven skills layer:

- Orchestrator: controls the workflow from start to finish.
- Jira Agent: converts Jira or free-text prompts into structured requirements.
- Repo Agent: clones the repository and analyzes its conventions and structure.
- Code Agent: performs implementation inside a workspace through a stable orchestrator-facing interface.
- Testing Agent: runs project-appropriate tests and quality checks.
- Error Agent: classifies failures and prevents infinite healing loops.
- GitHub Agent: commits, pushes, and opens a pull request.
- Prompt Builder: turns requirements plus repo context into stronger prompts.
- Skills Manager: loads AgentSkills from `.agents/skills/` using the `load_skills_from_dir()` loader and injects matching guidance into prompts via progressive disclosure.
- MCP Server: exposes Jira and GitHub capabilities as tools.

This split is useful because each part has one clear responsibility. That makes the workflow easier to test, replace, and extend.

### Architecture Layers

- Input layer: the user starts the workflow through the CLI or Python module entry point.
- Control layer: the orchestrator manages state, sequencing, retries, and final reporting.
- Understanding layer: the Jira Agent and Repo Agent convert the problem and codebase into structured context.
- Planning layer: the Prompt Builder, Skills Manager, and solution-design step convert context into an implementation strategy.
- Execution layer: the Code Agent writes or modifies code inside the workspace and applies deterministic safety nets for common generated-project failures.
- Validation layer: the Testing Agent and Error Agent verify quality, classify failures, and support healing.
- Delivery layer: the GitHub Agent commits the result, pushes the branch, and opens the pull request.

### Architecture Flow

```mermaid
flowchart TD
   A[User Input<br/>Jira Story ID or Prompt] --> B[CLI Entry<br/>cli/main.py]
   B --> C[Orchestrator<br/>agent/orchestrator.py]
   C --> D[Jira Agent<br/>agent/jira_agent.py]
   D --> E[Repository Agent<br/>agent/repo_agent.py]
   E --> F[Prompt Builder<br/>agent/prompt_builder.py]
   F --> S[Skills Manager<br/>agent/skills/manager.py]
   S --> SD[AgentSkills Loader<br/>agent/skills/loader.py]
   SD --> SK[.agents/skills/ SKILL.md files]
   SK --> G[Code Agent<br/>agent/code_agent.py]
   G --> H[Workspace Files<br/>Generated or Modified Project]
   H --> I[Testing Agent<br/>agent/testing_agent.py]
   I --> J{Tests Pass?}
   J -- No --> K[Error Agent<br/>agent/error_agent.py]
   K --> G
   J -- Yes --> L[Validation Step]
   L --> M[GitHub Agent<br/>agent/github_agent.py]
   M --> N[Commit Push and PR]
   N --> O[Execution Report]
```

#### Architecture Flow Without Mermaid

```text
User Input (Jira Story ID or Prompt)
   |
   v
CLI Entry (cli/main.py)
   |
   v
Orchestrator (agent/orchestrator.py)
   |
   +--> Jira Agent (agent/jira_agent.py)
   |
   +--> Repository Agent (agent/repo_agent.py)
   |
   +--> Prompt Builder (agent/prompt_builder.py)
   |
   v
Skills Manager
(agent/skills/manager.py)
   |
   v
AgentSkills Loader (agent/skills/loader.py)
   |
   v
.agents/skills/ SKILL.md files (18 skills)
   |
   v
Code Agent Layer
(agent/code_agent.py)
   |
   v
Workspace Files (generated or modified code)
   |
   v
Testing Agent (agent/testing_agent.py)
   |
   v
Are tests passing?
   | yes                          | no
   v                              v
Validation Step              Error Agent
   |                         (agent/error_agent.py)
   |                              |
   |                              v
   |----------------------> Back to code generation
   |
   v
GitHub Agent (agent/github_agent.py)
   |
   v
Commit, Push, Pull Request
   |
   v
Execution Report
```

The actual execution flow of the system is:

1. The user starts the agent through `agent run`, `python -m app`, or a prompt-based command.
2. `cli/main.py` loads configuration, validates credentials, and creates the orchestrator.
3. `agent/orchestrator.py` starts the workflow and initializes state tracking.
4. `agent/jira_agent.py` either fetches a Jira story or converts a natural-language prompt into structured requirements.
5. `agent/repo_agent.py` clones the repository, creates a working branch, and analyzes the project structure.
6. `agent/prompt_builder.py` helps generate a focused solution-design and implementation plan.
7. `agent/skills/loader.py` reads all `SKILL.md` files from `.agents/skills/` via `load_skills_from_dir()`, parsing YAML frontmatter to build `AgentSkill` objects with name, description, triggers, and full content.
8. `agent/skills/manager.py` applies progressive disclosure: all 18 skills are listed in an `<available_skills>` block; only trigger-matched skills have their full content injected as `<EXTRA_INFO>` blocks into the prompts.
9. `agent/code_agent.py` generates workspace files and applies deterministic repairs for recurring issues such as missing tests, missing templates, and Flask database wiring defects.
10. `agent/testing_agent.py` runs install, lint, build, and test commands depending on the detected project type.
11. If something fails, `agent/error_agent.py` classifies the failure and supports the self-healing loop.
12. After successful validation, `agent/github_agent.py` stages changes, commits, pushes, and creates a pull request.
13. The orchestrator returns a final execution report with status, changed files, test results, and PR details.

This flow is important because it shows that the project is not a single AI call. It is a controlled sequence of planning, execution, verification, and delivery.

### Architecture Explanation

- The CLI or module entry point receives the user's request.
- The orchestrator controls the full lifecycle and maintains workflow state.
- The Jira Agent turns input into structured requirements.
- The Repo Agent prepares the target repository and extracts coding context.
- The Prompt Builder improves the quality of the implementation and design prompts.
- The Skills Loader (`agent/skills/loader.py`) reads all 18 `SKILL.md` files from `.agents/skills/` using `load_skills_from_dir()`, parsing YAML frontmatter into `AgentSkill` objects.
- The Skills Manager applies progressive disclosure: all 18 skill descriptions are listed in `<available_skills>`; only trigger-matched skills inject their full content as `<EXTRA_INFO>` blocks — keeping token usage low while making all knowledge available.
- The Code Agent layer performs actual coding work inside the workspace and can apply deterministic fallback fixes when common failures are detected.
- The Testing Agent verifies the output against the target project's stack.
- The Error Agent supports retry and healing logic when tests fail.
- The GitHub Agent converts successful work into a commit, push, and PR.

This architecture is used because autonomous coding works best when planning, execution, validation, and delivery are separated but coordinated by one controller.

## 3. End-to-End Workflow

The implemented pipeline is:

1. Accept a Jira story ID or natural-language prompt.
2. Convert the request into structured requirements.
3. Clone the target repository and create a feature branch.
4. Analyze the codebase to detect language, framework, test setup, and likely edit points.
5. Produce a solution design plan.
6. Generate or modify code in the workspace through the code agent interface.
7. Run tests and quality checks.
8. If tests fail, analyze the error and attempt targeted healing.
9. Validate the result against acceptance criteria.
10. Commit, push, and create a GitHub pull request.

This sequence is the main value of the project: it is not only a code generator, but a delivery pipeline controller.

### Workflow Of Autonomous Dev Agent

The complete working flow of the project is:

1. User gives input:
   A Jira story ID or a natural-language prompt is passed to the system through the CLI.
2. CLI starts execution:
   `cli/main.py` loads configuration, validates environment variables, and starts the orchestrator.
3. Orchestrator creates workflow state:
   `agent/orchestrator.py` tracks the current step, errors, generated files, test results, and PR output.
4. Requirements are prepared:
   `agent/jira_agent.py` fetches Jira issue details or converts the prompt into structured JSON requirements.
5. Repository is prepared:
   `agent/repo_agent.py` clones the target repository, creates a branch, and analyzes framework, language, and coding patterns.
6. Solution plan is generated:
   `agent/prompt_builder.py` and the design step create implementation guidance before code is written.
7. Skills are loaded:
   `agent/skills/loader.py` scans `.agents/skills/` with `load_skills_from_dir()`, parsing each `SKILL.md` frontmatter into an `AgentSkill` object (name, description, triggers, content).
8. Skills are injected with progressive disclosure:
   `agent/skills/manager.py` outputs an `<available_skills>` listing (description only for all 18 skills) and `<EXTRA_INFO>` blocks (full content) only for skills whose `triggers` match the current prompt context.
9. Code is generated:
   `agent/code_agent.py` generates or modifies files in the workspace and applies deterministic repair rules for known failure classes.
9. Tests are executed:
   `agent/testing_agent.py` runs the correct install, build, lint, and test commands for the detected stack.
10. Errors are analyzed:
   `agent/error_agent.py` identifies root-cause patterns and helps prevent repeated failed repair loops.
11. Validation is performed:
    The implementation is checked against the story acceptance criteria and test outcome.
12. GitHub delivery happens:
    `agent/github_agent.py` stages changes, commits them, pushes the branch, and creates a pull request.
13. Final output is produced:
    The orchestrator returns the workflow result including status, changed files, tests, and PR URL.

### Why This Workflow Is Important

- It converts raw requirements into structured engineering work.
- It ensures repository context is understood before code generation starts.
- It includes validation and repair, not just code writing.
- It connects implementation directly to Git and GitHub delivery.
- It makes the whole system suitable for autonomous development demonstrations.

### Project Structure

```text
autonomous-dev-agent/
├── .agents/
│   └── skills/                     # AgentSkills standard skill directory
│       ├── flask-core/SKILL.md     # Flask app factory pattern
│       ├── flask-sqlalchemy/SKILL.md  # SQLAlchemy init_app rules
│       ├── flask-auth/SKILL.md     # Flask-Login auth patterns
│       ├── flask-test-fixtures/SKILL.md # pytest conftest fixtures
│       ├── pytest-basics/SKILL.md  # Test layout and smoke tests
│       ├── html-ui-home/SKILL.md   # Bootstrap landing page
│       ├── user-roles/SKILL.md     # RBAC patterns
│       ├── template-coverage/SKILL.md # TemplateNotFound prevention
│       ├── dependency-compatibility/SKILL.md # requirements.txt compat
│       ├── autonomous-workflow/SKILL.md # Orchestrator stage rules
│       ├── repo-analysis/SKILL.md  # Framework detection schema
│       ├── prompt-contracts/SKILL.md # JSON + FILE block contracts
│       ├── deterministic-healing/SKILL.md # Self-heal rules
│       ├── workspace-generation/SKILL.md # File writing patterns
│       ├── multi-stack-testing/SKILL.md # Multi-language test commands
│       ├── github-delivery/SKILL.md # Git + PR conventions
│       ├── jira-requirements/SKILL.md # Requirement parsing schema
│       └── blog-app-patterns/SKILL.md # Blog CRUD + auth patterns
├── agent/
│   ├── orchestrator.py     # Master workflow controller
│   ├── jira_agent.py       # Jira integration + requirement parsing
│   ├── repo_agent.py       # Repository cloning + analysis
│   ├── code_agent.py       # Code generation + deterministic auto-healing
│   ├── openhands_agent.py  # OpenHands workflow integration
│   ├── openhands_runtime.py # OpenHands runtime wrapper
│   ├── testing_agent.py    # Multi-language test runner
│   ├── github_agent.py     # Git operations + PR creation
│   ├── error_agent.py      # Error analysis and retry protection
│   ├── prompt_builder.py   # Prompt engineering for implementation
│   ├── skills/
│   │   ├── loader.py       # load_skills_from_dir() — YAML frontmatter parser
│   │   ├── manager.py      # SkillsManager — progressive disclosure injection
│   │   ├── skills.md       # Legacy fallback monolithic skill rules
│   │   └── __init__.py     # Package exports
│   └── config.py           # Configuration management
├── app/
│   ├── __main__.py         # Supports python -m app
│   └── main.py             # App entry point
├── mcp/
│   └── server.py           # MCP server (Jira + GitHub tools)
├── cli/
│   ├── __init__.py         # CLI package export
│   └── main.py             # Rich CLI interface
├── sandbox/
│   ├── Dockerfile          # Multi-runtime container
│   └── docker-compose.yml  # Sandbox orchestration
├── tests/
│   └── test_agents.py      # Unit tests
├── workspace/
│   └── Demo_openHands_*/   # Timestamped generated project workspaces
│       ├── app.py           # Generated Flask app
│       ├── extensions.py    # Shared SQLAlchemy instance
│       ├── models.py        # Data models
│       ├── conftest.py      # Generated test fixtures
│       ├── requirements.txt # Generated dependency list
│       ├── templates/       # Generated HTML templates
│       └── tests/           # Generated test suite
├── README.md               # Project documentation
├── pyproject.toml          # Package and tool config
├── agent.sh                # Runner shell script
├── .env.example            # Environment template
├── requirements.txt        # Python dependencies
└── AUTONOMOUS_DEV_AGENT_REPORT.md # Project report
```

### Repository Folder Structure With File Responsibilities

- `agent/orchestrator.py`: main controller for the complete autonomous workflow.
- `agent/jira_agent.py`: fetches Jira stories or converts prompts into structured requirements.
- `agent/repo_agent.py`: clones repositories, creates branches, and analyzes the target codebase.
- `agent/code_agent.py`: exposes the code-generation interface used by the orchestrator and applies deterministic repairs for recurring generation failures.
- `agent/openhands_agent.py`: integrates OpenHands into the agent workflow for coding and fixing.
- `agent/openhands_runtime.py`: manages runtime execution and workspace interaction for OpenHands tasks.
- `agent/testing_agent.py`: detects project type and runs lint, build, and test commands.
- `agent/github_agent.py`: handles git operations and pull request creation.
- `agent/error_agent.py`: analyzes failures and detects repeated-error loops.
- `agent/prompt_builder.py`: builds high-quality prompts for design and implementation.
- `agent/skills/loader.py`: implements `load_skills_from_dir()` — scans `.agents/skills/`, parses YAML frontmatter from each `SKILL.md`, and returns `AgentSkill` objects with name, description, triggers, and content.
- `agent/skills/manager.py`: `SkillsManager` — loads all AgentSkills via the loader, provides progressive disclosure injection (`<available_skills>` listing + `<EXTRA_INFO>` for trigger-matched skills), and exposes `invoke_skill(name)` for explicit on-demand access.
- `agent/skills/skills.md`: legacy fallback monolithic skill rulebook used when no AgentSkills trigger fires.
- `.agents/skills/*/SKILL.md`: 18 individual AgentSkill files following the OpenHands AgentSkills standard — each has YAML frontmatter with `name`, `description`, `triggers`, and full domain-specific content.
- `agent/config.py`: defines structured configuration objects and validation logic.
- `app/main.py`: module-based startup entry point that forwards execution to the CLI.
- `app/__main__.py`: allows `python -m app` execution.
- `cli/main.py`: command-line interface, progress display, config loading, and orchestration trigger.
- `cli/__init__.py`: exports the CLI package interface.
- `mcp/server.py`: exposes Jira and GitHub capabilities through an MCP server.
- `sandbox/Dockerfile`: builds the multi-language runtime container used for isolated execution.
- `sandbox/docker-compose.yml`: defines containerized services for the agent and MCP server.
- `tests/test_agents.py`: unit tests for agent behavior and workflow control.
- `README.md`: project overview, setup, architecture, and usage documentation.
- `pyproject.toml`: package metadata, dependency definitions, and tool configuration.
- `requirements.txt`: direct Python dependency installation list.
- `agent.sh`: shell runner for local and Docker-based execution.
- `AUTONOMOUS_DEV_AGENT_REPORT.md`: project report document for explanation and demonstration.

### Folder-Level Purpose

- `.agents/`: contains the AgentSkills standard skill directory — 18 individual `SKILL.md` files, each with YAML frontmatter and domain-specific guidance.
- `agent/`: contains the core autonomous development logic including the skills loader and manager.
- `app/`: contains Python module entry points.
- `cli/`: contains the interactive command-line interface.
- `mcp/`: contains the tool server for MCP-based integrations.
- `sandbox/`: contains Docker runtime and deployment files.
- `tests/`: contains test coverage for the framework itself.
- `workspace/`: contains generated or cloned working projects.

### Demo Output Folder Structure

Workspace directories are created at `workspace/Demo_openHands_{timestamp}/` for each run.

```text
workspace/Demo_openHands_20260615_*/
|-- app.py
|-- extensions.py
|-- models.py
|-- conftest.py
|-- requirements.txt
|-- templates/
|   |-- base.html
|   |-- index.html
|   |-- login.html
|   |-- register.html
|   `-- dashboard.html
`-- tests/
    |-- __init__.py
    `-- test_smoke.py
```

### Why This Folder Structure Is Used

- `agent/` groups the autonomous workflow logic in one reusable package.
- `cli/` and `app/` separate user-facing execution from core logic.
- `mcp/` isolates tool-server responsibilities from the main runner.
- `sandbox/` keeps container infrastructure separate from Python business logic.
- `tests/` keeps framework validation independent from generated project output.
- `workspace/` isolates generated code and cloned repos from the controller codebase.

This structure is useful because it keeps the framework code, infrastructure code, and generated code clearly separated.

## 5. Top-Level Repository Parts

### agent/

This is the core application package. It contains the workflow controller and all specialized agents.

Why it is used:
It keeps the business logic separated from the CLI and packaging layer. That makes the system reusable from both command-line entry points and other Python integrations.

### app/

This package provides Python module entry points such as `python -m app` and `python -m app.main`.

Why it is used:
It gives a stable execution surface for users who prefer module invocation instead of the installed `agent` command.

### cli/

This package implements the command-line interface using Click and Rich.

Why it is used:
It makes the product operable by humans. Without the CLI, the system would only be a library. Click simplifies command parsing and Rich improves terminal output and progress visibility.

### mcp/

This package hosts the Model Context Protocol server.

Why it is used:
It exposes Jira and GitHub actions as tools so agent systems can call them in a structured, tool-based way instead of relying only on raw prompt text.

### sandbox/

This folder contains Docker artifacts for isolated execution.

Why it is used:
Autonomous code generation and test execution are safer and more reproducible in a containerized environment. It also allows multi-language support in one prepared runtime image.

### tests/

This folder contains pytest-based tests for the agent system itself.

Why it is used:
An autonomous workflow needs strong regression protection. These tests verify agent behavior, orchestration, parsing, and key workflow transitions.

### workspace/

This is the working area where the agent operates on cloned repositories or generated projects.

Why it is used:
It isolates generated or modified code from the framework code of the agent itself. That prevents self-mutation of the controller and makes each run easier to inspect.

### README.md

This is the product-level documentation.

Why it is used:
It explains the architecture, modes, quick start, and operating model for users and reviewers.

### pyproject.toml

This is the packaging and tool configuration file.

Why it is used:
It defines installable metadata, dependencies, test settings, and the `agent` console script. It is the standard Python packaging entry point for this repository.

### requirements.txt

This is the explicit dependency list.

Why it is used:
It provides a direct installation path, especially useful for runtime images and simpler environments where editable installs are still paired with dependency pinning.

### agent.sh

This is a shell launcher for local or Docker-based execution.

Why it is used:
It reduces setup friction by auto-creating a virtual environment locally and by providing a switch for Docker-based runs.

## 6. Core Agent Package Breakdown

### agent/orchestrator.py

Role:
This is the master controller. It defines workflow steps, tracks state, calls the sub-agents in sequence, records errors, and returns a final execution report.

Why it is used:
Without an orchestrator, the system would be a collection of disconnected utilities. This file is the coordination layer that turns multiple tools into one autonomous product.

### agent/jira_agent.py

Role:
Fetches Jira issue data or converts a free-text prompt into structured development requirements using the LLM.

Why it is used:
Raw Jira descriptions are noisy and inconsistent. This agent normalizes the input into a predictable JSON structure that the rest of the pipeline can rely on.

### agent/repo_agent.py

Role:
Clones the target repository, creates a branch, inspects the codebase tree, reads key files, and produces repository analysis.

Why it is used:
Code generation is only useful when it follows the target repository's existing framework, language, style, and layout. This agent provides that context.

### agent/prompt_builder.py

Role:
Builds structured prompts for solution design and implementation.

Why it is used:
Prompt quality directly affects generated code quality. This component separates prompt engineering from orchestration logic so the prompt strategy can evolve independently.

### agent/code_agent.py

Role:
Provides the orchestrator-facing code generation API, writes generated files into the workspace, and applies deterministic fallbacks for recurring issues.

Why it is used:
It preserves a clean abstraction boundary for the orchestrator while also protecting the workflow from common generated-project failures such as missing tests, missing templates, and Flask SQLAlchemy misconfiguration.

### agent/skills/loader.py

Role:
Implements `load_skills_from_dir()` following the OpenHands AgentSkills standard. Scans `.agents/skills/`, reads each `SKILL.md` file, parses YAML frontmatter (name, description, triggers, license, metadata), and returns structured `AgentSkill` objects. Uses no external YAML library — the parser is built-in for zero-dependency portability.

Why it is used:
The OpenHands SDK `load_skills_from_dir` requires the full SDK installation. This implementation provides the same interface natively, so the project is not blocked on SDK availability while still following the published AgentSkills specification.

### agent/skills/manager.py and .agents/skills/

Role:
The `SkillsManager` class loads all 18 `AgentSkill` objects from `.agents/skills/` via `load_skills_from_dir()` and injects them into prompts using progressive disclosure:

1. `<available_skills>` block — all 18 skills listed with name and description only (small token cost, always present).
2. `<EXTRA_INFO>` blocks — full skill content injected only for skills whose `triggers` match the current prompt context.
3. `invoke_skill(name)` — explicit on-demand full-content injection by skill name.

The `.agents/skills/` directory contains 18 individual skill directories, each with a `SKILL.md` using proper YAML frontmatter.

**Skills catalogue:**

| Skill | Triggers | Purpose |
|-------|----------|--------|
| `flask-core` | flask, navbar, jinja | App factory, blueprints, templates |
| `flask-sqlalchemy` | sqlalchemy, db, sqlite | init_app pattern, model imports |
| `flask-auth` | auth, login, register, flask-login | Flask-Login, password hashing |
| `flask-test-fixtures` | fixture, conftest, create_all | pytest fixtures with in-memory DB |
| `pytest-basics` | pytest, tests, no tests found | Test layout, smoke test scaffold |
| `html-ui-home` | navbar, hero section, bootstrap | Responsive Bootstrap landing page |
| `user-roles` | roles, admin, authorization | RBAC decorator, 403 handling |
| `template-coverage` | template not found, render_template | Stub HTML for missing templates |
| `dependency-compatibility` | requirements, version conflict | Flask/SQLAlchemy compat versions |
| `autonomous-workflow` | orchestrator, workflow, healing | Pipeline stage rules |
| `repo-analysis` | framework detection, language | Analysis output schema |
| `prompt-contracts` | json output, file blocks | Prompt output format contracts |
| `deterministic-healing` | healing, self-heal, retry loop | Deterministic fix rules by error class |
| `workspace-generation` | workspace, generated files | Safe file writing patterns |
| `multi-stack-testing` | jest, go test, no tests found | Multi-language test command selection |
| `github-delivery` | github, pull request, commit | Branch naming, PR body template |
| `jira-requirements` | jira, story, acceptance criteria | Structured requirement extraction |
| `blog-app-patterns` | blog, dashboard, posts, admin | Blog CRUD, auth, role-guard patterns |

Why it is used:
Progresssive disclosure keeps the system prompt small while still making all skill knowledge accessible. Skills with matching triggers fire automatically. The agent can also call `invoke_skill()` explicitly for any skill not matched by trigger — this mirrors the OpenHands SDK model exactly.

### agent/openhands_agent.py

Role:
Defines the OpenHands development agent, task context, task result, and workflow integration layer used during implementation and fixes.

Why it is used:
This is the bridge between your workflow controller and OpenHands' autonomous coding capability. It packages requirements, repo context, and testing expectations into executable development tasks.

### agent/openhands_runtime.py

Role:
Wraps OpenHands runtime behavior and handles sandbox task execution, output collection, and modified-file detection.

Why it is used:
It isolates low-level runtime concerns from business logic. That keeps the orchestration layer simpler and makes future runtime changes easier.

### agent/testing_agent.py

Role:
Detects project type and runs the appropriate install, lint, build, and test commands for Python, Node.js, Go, Java, and Rust.

Why it is used:
The agent is intended to work across multiple ecosystems, so testing cannot be hardcoded to only one language stack. This component gives the system cross-stack execution capability.

### agent/error_agent.py

Role:
Classifies failures, extracts likely root causes, identifies affected files, suggests healing strategies, and detects repeated failure loops.

Why it is used:
Autonomous repair is risky if the system keeps retrying the same broken fix. This agent adds control and prevents wasteful infinite loops.

### agent/github_agent.py

Role:
Stages changes, commits, pushes a branch, creates a GitHub pull request, and optionally applies labels.

Why it is used:
The goal of the product is not just code generation but delivery into a real engineering workflow. GitHub integration is what closes that loop.

### agent/config.py

Role:
Defines typed dataclass-based configuration for Jira, GitHub, OpenHands, and general runtime settings.

Why it is used:
Configuration needs to be validated and structured. Dataclasses reduce configuration sprawl and make settings easier to reason about.

## 7. CLI and Application Layer

### cli/main.py

Role:
Defines the `agent` CLI, loads environment variables, validates required configuration, shows progress, and invokes the orchestrator.

Why it is used:
This is the main user interface. It turns the framework into a usable developer tool and improves operability with structured output.

### cli/__init__.py

Role:
Exports the CLI object.

Why it is used:
It keeps package imports clean and supports the console-script integration defined in packaging.

### app/main.py and app/__main__.py

Role:
Provide module-based startup by delegating directly to the CLI.

Why it is used:
These files improve usability and compatibility with Python's `-m` execution model.

## 8. MCP Server Layer

### mcp/server.py

Role:
Defines an MCP server exposing Jira and GitHub operations such as fetching stories, updating status, adding comments, reading repo files, and creating pull requests.

Why it is used:
MCP is useful when the system needs tool-based interoperability with agent platforms. It gives structured APIs to external AI clients without forcing them to call raw REST endpoints directly.

## 9. Sandbox and Deployment Layer

### sandbox/Dockerfile

Role:
Builds a runtime image with Python, Node.js, Java, Go, Rust, test tooling, and the agent package installed.

Why it is used:
The agent targets polyglot repositories. A single prepared image with multiple toolchains allows the same automation workflow to operate across different project types.

### sandbox/docker-compose.yml

Role:
Defines the main agent service and MCP server service with mounted workspace volumes and environment settings.

Why it is used:
It standardizes deployment, makes local setup faster, and supports isolated repeatable execution.

## 10. Testing Strategy

### tests/test_agents.py

Role:
Tests Jira parsing helpers, code-generation delegation, project-type detection, output parsing, and orchestrator workflow behavior.

Why it is used:
This file verifies that the autonomous control flow behaves correctly even when external systems are mocked. That is important because the project depends on LLMs, GitHub, Jira, and OpenHands, which are expensive or unstable to hit during unit tests.

## 11. Demonstration Workspace Output

Workspace directories are created at `workspace/Demo_openHands_{timestamp}/` for each agent run. The contents below reflect a blog+auth run completed June 15, 2026 with status COMPLETE.

### app.py

Role:
Generated Flask application with `create_app()` factory, routes for home, login, register, logout, and dashboard, wired to Flask-Login and Flask-SQLAlchemy.

Why it is used:
It demonstrates that the autonomous workflow can generate a complete multi-route application from a natural-language prompt, following the `flask-core` and `flask-auth` skill rules.

### extensions.py

Role:
Holds the shared `db = SQLAlchemy()` and `login_manager = LoginManager()` instances, initialized with `init_app(app)` in `create_app()`.

Why it is used:
This pattern is enforced by the `flask-sqlalchemy` and `flask-auth` skills and avoids circular import failures between `app.py` and `models.py`.

### models.py

Role:
Defines `User` model (with `UserMixin`, `password_hash`, `role`) and optionally `Post` model with `author_id` foreign key.

Why it is used:
It shows data-modeling output following the `flask-sqlalchemy` and `user-roles` skill rules — `from extensions import db` is placed at the top before any class definition.

### templates/

Role:
Generated HTML templates: `base.html` (Bootstrap navbar), `index.html` (hero), `login.html`, `register.html`, `dashboard.html`.

Why it is used:
The `template-coverage` skill ensures every `render_template()` call has a matching file. The `html-ui-home` skill ensures proper Bootstrap structure.

### tests/ and conftest.py

Role:
`conftest.py` with `sqlite:///:memory:` app fixture and `client` fixture. `tests/test_smoke.py` with basic route assertions.

Why it is used:
The `flask-test-fixtures` and `pytest-basics` skills enforce proper isolation. The `deterministic-healing` skill auto-creates these files if generation skips them.

## 12. Key Dependencies and Why They Were Chosen

- `openai`: used for requirement extraction, solution design, and validation.
- `openhands-ai`: retained for OpenHands runtime integration and compatibility paths.
- `mcp`: used to expose Jira and GitHub operations as tool calls.
- `httpx` and `aiohttp`: used for async HTTP communication with external services.
- `PyGithub` and direct GitHub API calls: used for repository and PR automation.
- `gitpython` plus subprocess git usage: used for local git operations and repository state management.
- `click`: used to build a clean CLI.
- `rich`: used to provide readable CLI output and progress reporting.
- `pydantic`: useful for typed data handling and future validation-heavy expansion.
- `python-dotenv`: used to load configuration from `.env`.
- `tenacity`: included to support retry-friendly workflows around unstable external systems.
- `pytest`, `pytest-asyncio`, `pytest-mock`: used for unit and async workflow testing.
- `docker`: used to support isolated runtime execution.

These libraries were chosen because the project sits at the intersection of orchestration, AI execution, external APIs, and software delivery.

## 13. Why This Design Works

This design is effective because it separates concern areas clearly:

- Requirement understanding is handled separately from code generation.
- Repo understanding is done before implementation, which reduces blind edits.
- Testing and error analysis are explicit workflow stages, not afterthoughts.
- Delivery to GitHub is part of the system, so value is measured in shippable output.
- Docker and OpenHands provide optional safer execution boundaries for autonomous actions.
- AgentSkills with progressive disclosure keep token usage low while making all 18 skill rules available on demand — skills fire automatically when trigger keywords match the prompt.
- Each skill lives in its own `SKILL.md` file with YAML frontmatter, making them easy to review, add, or modify without touching any Python code.
- Deterministic self-healing rules for recurring failures (SQLAlchemy init, IndentationError, TemplateNotFound, NoTestsFound) prevent infinite retry loops before they start.

In short, the project is not just an LLM wrapper. It is an autonomous software delivery pipeline with dedicated layers for planning, execution, validation, and release.

## 14. Demonstration Summary

### Validated End-to-End Run (June 15, 2026)

The following complex prompt was run and completed successfully (`Status: COMPLETE`, all tests passed, PR created):

```
python -m cli.main run --prompt "enhance the blog application with interactive ui
and backend. add auth for user safety with database for storing data and user roles.
users can register or login. user can see features like home page and dashboard"
```

**Skills that fired automatically (trigger match):**
- `flask-auth` (triggers: auth, login, register)
- `flask-core` (triggers: flask, navbar, template)
- `flask-sqlalchemy` (triggers: database, db)
- `user-roles` (triggers: roles, admin)
- `blog-app-patterns` (triggers: blog, dashboard)
- `template-coverage` (triggers: render_template)
- `flask-test-fixtures` (triggers: conftest, create_all)

**Result:** Generated workspace with `app.py`, `extensions.py`, `models.py`, `conftest.py`, `requirements.txt`, `templates/`, and `tests/` — all tests passed on first attempt.

### Standard Demonstration Narrative

1. Start from a Jira story or natural-language prompt.
2. Show the orchestrator breaking work into 13 stages.
3. Explain the role of each specialized agent.
4. Show the `<available_skills>` listing — all 18 skills visible with descriptions.
5. Show `<EXTRA_INFO>` blocks — only trigger-matched skills injected into the prompt.
6. Show the generated workspace project as proof of execution.
7. Show all tests passing.
8. Show the PR created on GitHub.

That sequence makes it clear why every part of the repository exists.

## 15. Final Conclusion

Autonomous Dev Agent is designed to behave like an AI software engineer operating inside a controlled workflow. Each folder and file in the repository supports one part of that goal: input understanding, repository analysis, implementation, testing, error recovery, environment isolation, or delivery automation.

The AgentSkills system (`agent/skills/loader.py`, `agent/skills/manager.py`, `.agents/skills/`) is the key improvement over prompt-only approaches. It follows the OpenHands AgentSkills specification: skills are defined as individual `SKILL.md` files with YAML frontmatter, loaded via `load_skills_from_dir()`, and injected into prompts using progressive disclosure. This means the LLM always sees what skills are available, but only receives full skill content when the task context actually calls for it.

The main reason each part exists is consistency. Autonomous systems fail when context, testing, and output control are weak. This repository adds those control points deliberately — through structured skills, deterministic healing rules, and explicit workflow stages — which is what makes the automation practical instead of purely experimental.

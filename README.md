# cursor-cloud-agent

A multi-language toolkit for building long-running automated tasks with Cursor Cloud Agent.

## Tech Stack

| Layer | Tools |
|-------|-------|
| Python | uv, pytest, ruff, httpx, pydantic, schedule |
| TypeScript | pnpm, vitest, ESLint, TypeScript, tsx, zod |
| Container | Docker, Docker Compose |

## Quick Start

```bash
# Install all dependencies
make install

# Run Python demo
make run-py

# Run TypeScript demo (dev mode with hot reload)
make run-ts

# Run all tests
make test

# Run all linters
make lint

# Build TypeScript
make build

# Docker
make docker-build
make docker-run
```

## Project Structure

```
.
├── agent/              # Python package — task runner & CLI
│   ├── __init__.py
│   ├── cli.py          # CLI entry point
│   └── task.py         # Async task runner with concurrency control
├── src/                # TypeScript source
│   ├── index.ts        # Entry point
│   ├── task-runner.ts  # Task runner with concurrency control
│   └── task-runner.test.ts
├── tests/              # Python tests
│   └── test_task.py
├── pyproject.toml      # Python project config (uv)
├── package.json        # Node.js project config (pnpm)
├── tsconfig.json       # TypeScript config
├── eslint.config.js    # ESLint config
├── Dockerfile          # Multi-stage: python-base & node-base
├── docker-compose.yml  # Service definitions
└── Makefile            # Common dev commands
```

## Use Cases

This toolkit is designed for **long-running automated tasks** via Cursor Cloud Agent:

- **Data pipelines** — scheduled fetch, transform, load
- **Monitoring** — periodic health checks, alerting
- **Code automation** — batch refactoring, code generation
- **API integration** — webhook handlers, data sync between services
- **Report generation** — scheduled analytics, notifications

## Development

```bash
# Python: lint + test
make lint-py
make test-py

# TypeScript: lint + test + typecheck
make lint-ts
make test-ts
pnpm typecheck
```

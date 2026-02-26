# AGENTS.md

## Cursor Cloud specific instructions

### Overview

This is a multi-language project with **Python** and **TypeScript** components, both providing an async task runner for long-running automated tasks. See `README.md` for project structure and available `make` commands.

### Environment prerequisites

- **Python 3.12+** with `uv` (installed at `~/.local/bin/uv`)
- **Node.js 22+** with `pnpm` (via nvm)
- **Docker** with `docker compose` (configured with `fuse-overlayfs` storage driver and `iptables-legacy` for nested container environments)

### Key commands

All standard commands are in `Makefile`. Quick reference:

| Action | Command |
|--------|---------|
| Install all deps | `make install` |
| Python lint | `make lint-py` |
| Python test | `make test-py` |
| Python run | `make run-py` |
| TS lint | `make lint-ts` |
| TS test | `make test-ts` |
| TS build | `make build` |
| TS run (dev) | `make run-ts` |
| Docker build | `make docker-build` |

### Non-obvious caveats

- **uv PATH**: `uv` is installed at `~/.local/bin/`. If the shell doesn't find `uv`, run `source $HOME/.local/bin/env` first.
- **pnpm esbuild**: `esbuild` build scripts are allowed via `pnpm.onlyBuiltDependencies` in `package.json`. Without this, `vitest` will fail.
- **Docker in Cloud Agent VM**: The VM runs inside a Firecracker microVM. Docker requires `fuse-overlayfs` storage driver and `iptables-legacy`. The Docker daemon must be started manually with `sudo dockerd &` before use.
- **pytest-asyncio**: Uses `asyncio_mode = "auto"` (set in `pyproject.toml`), so async test functions don't need explicit `@pytest.mark.asyncio` markers on every test — but the class/module must still import it.

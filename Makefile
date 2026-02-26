.PHONY: install install-py install-ts lint lint-py lint-ts test test-py test-ts build build-ts run-py run-ts docker-build docker-run clean

# Install all dependencies
install: install-py install-ts

install-py:
	uv sync --extra dev

install-ts:
	pnpm install

# Lint
lint: lint-py lint-ts

lint-py:
	uv run ruff check agent/ tests/

lint-ts:
	pnpm lint

# Test
test: test-py test-ts

test-py:
	uv run pytest tests/ -v

test-ts:
	pnpm test

# Build
build: build-ts

build-ts:
	pnpm build

# Run
run-py:
	uv run agent demo

run-ts:
	pnpm dev

# Docker
docker-build:
	docker compose build

docker-run:
	docker compose up

# Clean
clean:
	rm -rf dist/ .venv/ node_modules/ __pycache__/ .pytest_cache/ .ruff_cache/

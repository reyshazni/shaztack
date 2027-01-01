PYTHON ?= python3
RUFF = uvx ruff@0.17.8

.PHONY: check test lint

check: lint test ## All that must pass before a commit

test: ## The tests, next to each other
	$(PYTHON) tests/run.py

lint: ## Mistakes, order of imports, and functions that do too much
	$(RUFF) check --no-cache scripts tests

PY ?= python3
PLATFORM ?= all

.PHONY: help install install-dev validate tokens build clean sync test ci hooks

help:
	@echo "Targets:"
	@echo "  install      pip-install in editable mode (creates the llm-instructions CLI)"
	@echo "  install-dev  install + dev extras (pytest)"
	@echo "  validate     run schema + minimalism lints over sources/"
	@echo "  tokens       print token budget table for bundle and every skill"
	@echo "  test         run pytest"
	@echo "  build        render sources/ -> dist/ (runs validate + tokens first)"
	@echo "  ci           validate + tokens + test + build (the full pre-commit gate)"
	@echo "  clean        rm -rf dist/"
	@echo "  sync         sync into TARGET=path [PLATFORM=claude|copilot|codex|all] (default: all)"
	@echo "  hooks        enable .githooks/ as the repo's git hook path"

install:
	$(PY) -m pip install -e .

install-dev:
	$(PY) -m pip install -e '.[dev]'

validate:
	$(PY) -m llm_instructions.validate

tokens:
	$(PY) -m llm_instructions.tokens

test:
	$(PY) -m pytest -q

build: validate tokens
	$(PY) -m llm_instructions.build

ci: validate tokens test build

clean:
	rm -rf dist/

sync:
	@if [ -z "$(TARGET)" ]; then \
		echo "Usage: make sync TARGET=/path/to/repo [PLATFORM=claude|copilot|codex|all]"; exit 2; \
	fi
	$(PY) -m llm_instructions.cli sync --target $(TARGET) --platform $(PLATFORM)

hooks:
	git config core.hooksPath .githooks
	@echo "git hooks enabled — pre-commit will now run 'make ci'"

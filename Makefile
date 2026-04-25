PY ?= python3

.PHONY: help install validate tokens build clean sync test

help:
	@echo "Targets:"
	@echo "  install   pip-install in editable mode (creates the llm-instructions CLI)"
	@echo "  validate  run schema + minimalism lints over sources/"
	@echo "  tokens    print token budget table for bundle and every skill"
	@echo "  build     render sources/ -> dist/ (runs validate + tokens first)"
	@echo "  clean     rm -rf dist/"
	@echo "  sync      sync into TARGET=path PLATFORM=claude|copilot|codex|all"
	@echo "  test      run pytest"

install:
	$(PY) -m pip install -e .

validate:
	$(PY) -m llm_instructions.validate

tokens:
	$(PY) -m llm_instructions.tokens

build: validate tokens
	$(PY) -m llm_instructions.build

clean:
	rm -rf dist/

sync:
	@if [ -z "$(TARGET)" ] || [ -z "$(PLATFORM)" ]; then \
		echo "Usage: make sync TARGET=/path/to/repo PLATFORM=claude|copilot|codex|all"; exit 2; \
	fi
	$(PY) -m llm_instructions.cli sync --target $(TARGET) --platform $(PLATFORM)

test:
	$(PY) -m pytest -q

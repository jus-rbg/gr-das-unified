SHELL := /bin/bash
PYTHON ?= python3.10
VENV := venv
BIN := $(VENV)/bin
ACTIVATE := source $(BIN)/activate
ACTIVATE_PATH := $(abspath $(BIN))/activate
WRAPPER := gr-das
RELEASE := gr-das-unified-source.zip

.PHONY: install deps cli ccli mega-dashboard clean release-zip

install: cli

cli: deps
	$(ACTIVATE) && gr-das --help

ccli: deps
	$(ACTIVATE) && python scripts/cli.py --help

mega-dashboard: deps
	./$(WRAPPER) mega-dashboard

release-zip:
	zip -r $(RELEASE) . -x "$(RELEASE)" ".git/*" "dist/*" "build/*" ".venv/*" "venv/*" ".pyi-env/*" "artifacts/*" "exports/*" "data/telemetry_live.csv" "data/telemetry_live.parquet" "src/gr_das.egg-info/*" "*/__pycache__/*" "*.pyc" "*.pyo" "gr-das"

deps: $(BIN)/activate requirements.txt pyproject.toml | $(WRAPPER)
	$(ACTIVATE) && pip install --upgrade pip
	$(ACTIVATE) && pip install -r requirements.txt
	$(ACTIVATE) && pip install -e .
	@touch $(VENV)/.deps

$(BIN)/activate:
	$(PYTHON) -m venv $(VENV)

$(WRAPPER): $(BIN)/activate
	printf '#!/bin/bash\nsource "%s"\nexec gr-das "$$@"\n' "$(ACTIVATE_PATH)" > $@
	chmod +x $@

clean:
	rm -rf $(VENV)
	rm -f $(WRAPPER)

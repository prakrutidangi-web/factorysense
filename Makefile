PYTHON := python

install:
	uv pip install -e ".[dev]"

generate-data:
	$(PYTHON) -m factorysense.data.synthetic_data_generator

run-pipeline:
	$(PYTHON) -m factorysense.cli run

test:
	$(PYTHON) -m pytest tests -v

lint:
	$(PYTHON) -m ruff check src tests

format:
	$(PYTHON) -m ruff format src tests
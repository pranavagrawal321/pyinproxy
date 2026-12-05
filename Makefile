.PHONY: install-dev format lint build check clean

install-dev:
	python -m pip install -e ".[dev]"

format:
	ruff format .

lint:
	ruff check .

build:
	python -m build

check: build
	python -m twine check --strict dist/*

clean:
	rm -rf build dist *.egg-info .ruff_cache .coverage htmlcov

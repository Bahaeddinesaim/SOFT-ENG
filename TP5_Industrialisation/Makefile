.PHONY: install test lint build docs serve-docs train

install:
	poetry install --with dev,docs

train:
	poetry run python -m scripts.train_model

test:
	poetry run pytest --cov=src.sales_processing --cov-fail-under=80

lint:
	poetry run ruff check src app scripts tests docs/conf.py
	poetry run ruff format --check src app scripts tests docs/conf.py

build:
	poetry build

docs:
	poetry run sphinx-build -b html -W docs docs/_build/html

serve-docs: docs
	poetry run python -m http.server 8001 --bind 127.0.0.1 --directory docs/_build/html

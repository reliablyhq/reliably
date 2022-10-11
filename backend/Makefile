.PHONY: install
install:
	pip install --upgrade pip setuptools wheel
	pip install -r requirements/prod.txt

.PHONY: install-dev
install-dev: install
	pip install -r requirements/dev.txt
	pip install -e .

.PHONY: lint
lint:
	flake8 app/ tests/
	isort --check-only --profile black app/ tests/
	black --check --diff --line-length=80 app/ tests/
	mypy app/

.PHONY: sec
sec:
	bandit -r app

.PHONY: format
format:
	isort --profile black app/ tests/ migrations
	black --line-length=80 app/ tests/ migrations

.PHONY: tests
tests:
	pytest
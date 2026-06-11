.PHONY: install install-dev test lint format clean build publish example

install:
	pip install -e .

install-dev:
	pip install -e ".[all]"

test:
	pytest -v

test-cov:
	pytest -v --cov=contextcrush --cov-report=term-missing

lint:
	ruff check src tests
	black --check src tests

format:
	black src tests
	ruff check --fix src tests

clean:
	rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .coverage/ htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

build: clean
	python -m build

publish: build
	python -m twine upload dist/*

example:
	python examples/example_usage.py

demo:
	@echo "=== ContextCrush Demo ==="
	@echo "1. Compress a single file:"
	ccrush compress examples/sample_code.py --max-tokens 500
	@echo ""
	@echo "2. Compress a directory:"
	ccrush compress src/contextcrush --max-tokens 2000 --output crushed.txt
	@echo ""
	@echo "3. Check token count:"
	ccrush count examples/sample_code.py

.PHONY: install test lint clean build upload help

help:
	@echo "ContextCrush Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  install    Install package in development mode"
	@echo "  test       Run unit tests"
	@echo "  lint       Run linting checks"
	@echo "  clean      Clean build artifacts"
	@echo "  build      Build distribution packages"
	@echo "  upload     Upload to PyPI"
	@echo "  demo       Run a quick demo"

install:
	pip install -e .

test:
	python -m unittest discover -s tests -v

lint:
	python -m py_compile contextcrush/*.py
	@echo "Syntax check passed"

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf contextcrush/__pycache__/
	rm -rf tests/__pycache__/
	find . -name "*.pyc" -delete
	find . -name "*.pyo" -delete

build: clean
	python setup.py sdist bdist_wheel

upload: build
	twine upload dist/*

demo:
	@echo "=== JSON Compression Demo ==="
	@echo '{"users":[{"id":1,"name":"Alice"},{"id":2,"name":"Bob"},{"id":3,"name":"Charlie"}]}' | python -m contextcrush.cli pipe --type json --stats
	@echo ""
	@echo "=== Log Compression Demo ==="
	@echo "2024-01-01 10:00:00 INFO Request processed in 12ms
2024-01-01 10:00:01 INFO Request processed in 15ms
2024-01-01 10:00:02 ERROR Database connection failed" | python -m contextcrush.cli pipe --type log --stats

install:
	pip install -e .

install-dev:
	pip install -e .[dev]

test:
	pytest tests/

lint:
	python -m flake8 src/resume_cli/ src/prompts/ tests/

clean:
	rm -rf build/ dist/ *.egg-info __pycache__/

.PHONY: install install-dev test lint clean
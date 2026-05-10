.PHONY: install app test clean

install:
	pip install -r requirements.txt

app:
	python app.py

test:
	pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; \
	find . -name "*.pyc" -delete 2>/dev/null; \
	find . -name "*.pyo" -delete 2>/dev/null; \
	rm -rf .pytest_cache/ htmlcov/ .coverage

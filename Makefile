PYTHON ?= python3

.PHONY: test test-quick lint install clean

test:
	$(PYTHON) -m pytest tests/ -v

test-quick:
	$(PYTHON) -m pytest tests/ -x --tb=short -q

lint:
	$(PYTHON) -m ruff check scripts/ tests/ --select=E,F,W,B --ignore=E501

install:
	./install.sh

clean:
	rm -rf .pytest_cache .ruff_cache __pycache__ scripts/__pycache__ tests/__pycache__

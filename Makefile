# Definition of automated processes and recuring task in the WDC project

.DEFAULT_GOAL := help

help: ## Show this index of targets
	@awk -F ':.*## ' '/^[a-zA-Z0-9_-]+:.*## / {printf "  %-12s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

venv/bin/activate:
	python3 -m venv venv
	venv/bin/pip install -r requirements.txt

shell: venv/bin/activate ## Open a new shell with the venv active (leave with exit)
	@VIRTUAL_ENV="$(CURDIR)/venv" PATH="$(CURDIR)/venv/bin:$$PATH" "$$SHELL" -i

lint: ## Check the code with flake8
	flake8 .

pep8: ## Format the code with autopep8 (rewrites files)
	find wdc/ -name '*.py' -exec autopep8 --in-place '{}' \;
	find tests/ -name '*.py' -exec autopep8 --in-place '{}' \;
	autopep8 --in-place setup.py

freeze: ## Write the installed packages to requirements.txt
	pip freeze > requirements.txt

init: ## Install the packages from requirements.txt
	pip install -r requirements.txt

test: ## Run the unit tests
	FORCE_COLOR=1 python -m unittest discover tests "*_tests.py"

install: ## Install wdc from the source code
	pip install .

ci: pep8 lint test ## Format, lint and test before pushing (rewrites files)

dist: clean ## Build the source and wheel packages
	python -m build

whl: clean ## Build only the wheel package
	python -m build --wheel

clean: ## Remove the generated build directories
	rm -rf dist
	rm -rf build
	rm -rf wdc.egg-info

docker: dist ## Build a local docker image (uses sudo)
	sudo docker build . -t wdc:dev-latest --build-arg VERSION=latest

playground: docker ## Open a shell in the local docker image (uses sudo)
	sudo docker run -it -v $(shell pwd):/wdccode wdc:dev-latest sh

########################################################################################################################
# Project installation
########################################################################################################################

install:
	uv sync

########################################################################################################################
# Quality checks
########################################################################################################################

test:
	uv run pytest tests --cov src --cov-report term --cov-report=html --cov-report xml --junit-xml=tests-results.xml

format-check:
	uv run ruff format --check src tests

format-fix:
	uv run ruff format src tests

lint-check:
	uv run ruff check src tests

lint-fix:
	uv run ruff check src tests --fix

type-check:
	uv run mypy src

compress-files:
	tar czvf adnetw_bretonch.tar.gz \
  --exclude='.venv' \
  --exclude='__pycache__' \
  --exclude='*/__pycache__' \
  --exclude='curvature_results' \
  --exclude='isophotes_results' \
  --exclude='surface_results' \
  .

clean:
	rm -rf curvature_results isophotes_results surface_results

.PHONY: test check truth pipeline oracle

test:
	uv run pytest -q

check: test
	uv run dbt --version

truth:
	uv run python -m source_api.generate

pipeline:
	uv run python pipeline.py

oracle:
	uv run python -m bench.oracle

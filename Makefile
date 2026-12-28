.PHONY: test check truth

test:
	uv run pytest -q

check: test
	uv run dbt --version

truth:
	uv run python -m source_api.generate

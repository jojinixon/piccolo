# Self-healing data engineering agent

I am learning by building this project. Teach me as we go.

## Where things are

- `docs/PLAN.md`: the 60 steps, each with a "Done when" check. A ticked box means finished.
- `docs/lessons/`: detailed lessons, one file per phase. Only Phase 1 exists so far.
- `reference/phase-1/`: a tested solution for steps 1 to 7.

## How to work

1. Work on one step at a time. Read that step in `docs/PLAN.md`, and its lesson if there is one.
2. Before coding, explain the idea in plain words and list the files you will change.
3. Write the smallest code that passes the "Done when" check. Don't build later steps early.
4. Run the check and show me the real output. If it fails, fix the cause. Never weaken the check.
5. Tick the step in `docs/PLAN.md`, ask me one question to test my understanding, then stop.

Don't open `reference/` unless I ask you to compare or I am stuck. Never edit it.
If a later phase has no lesson, use the plan and explain in the same style as Phase 1.

## Rules that protect the benchmark

- The repair agent must never read `truth/`, `chaos/` or expected answers.
- The oracle must not share code or logic with the dbt models.
- Never edit tests, contracts or the oracle just to make something pass.
- Don't run or inspect holdout cases before step 57.

## Tools

- Use `uv run` for every command and `uv add` for packages. Keep versions pinned.
- Stay on dbt Core 1.12. Don't upgrade to dbt v2.
- Run dbt from `warehouse/` with `--profiles-dir .`.
- DuckDB allows one writing process at a time. Close connections promptly.
- Keep API keys in `.env`, which must never be committed.

# Repository Guidelines

## Project Structure & Modules
- `src/`: Core library code.
  - `core/` (state, node, edge, graph primitives)
  - `execution/` (compiler, executor, scheduler, message passing)
  - `checkpoint/` (in‑memory, sqlite, postgres savers)
  - `state_graph/` (StateGraph + builder + channels)
  - `tools/` (tool interface and built‑ins)
  - `utils/` (validation, serialization, typing)
- `tests/`: Pytest suites (`unit/`, `integration/`, `examples/`).
- `examples/`: Runnable sample graphs and agents.
- `docs/`: Getting started, API, tutorials.

## Setup, Build, and Test
- Create env: `python3 -m venv .venv && source .venv/bin/activate`
- Install deps: `pip install -r requirements.txt`
- Editable install: `pip install -e .` (for local development)
- Run tests: `pytest -q` (add `-k name` to filter)
- Coverage: `pytest -q --cov=src --cov-report=term-missing`
- Examples: `python examples/simple_graph.py`

## Coding Style & Naming
- Language: Python 3.11+. Use type hints everywhere.
- Style: PEP 8; prefer pure, small functions; no unused params.
- Formatting/Linting: use `black` (88 cols) and `ruff`/`isort` if configured.
- Naming: modules `snake_case.py`; classes `PascalCase`; functions/vars `snake_case`;
  constants `UPPER_SNAKE_CASE`.
- Public API: keep imports stable under `src/` and avoid leaking internals.

## Testing Guidelines
- Framework: `pytest` with `tests/unit`, `tests/integration`, `tests/examples`.
- Names: files `test_*.py`, functions `test_*`, fixtures in `conftest.py`.
- Determinism: mock LLMs/tools and external I/O; no network in tests.
- Coverage target: ≥ 80% for touched modules; add regression tests for fixes.
- Examples should be smoke‑tested (quick, non‑networked paths).

## Commit & Pull Request Guidelines
- Commits: prefer Conventional Commits (e.g., `feat:`, `fix:`, `refactor:`, `docs:`, `test:`).
- Scope: small, focused changes; include rationale in the body when non‑obvious.
- PRs: clear description, checklist of impacted areas, linked issues, tests added/updated,
  and example/README updates when behavior changes. Ensure `pytest` and linters pass.

## Security & Configuration Tips
- Secrets: never commit keys; use env vars and add a `.env.example` when relevant.
- Checkpointing: keep test savers in‑memory; use SQLite/Postgres only in integration tests.
- Reproducibility: seed RNGs and freeze deps in `requirements.txt` for examples/tests.

## Architecture Notes
- Primary abstraction is a stateful execution model (State, Nodes, Edges, Graph, Compiler, Executor).
- Prefer data‑driven reducers and explicit message passing; avoid hidden globals or side effects.


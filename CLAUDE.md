# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

The goal of this project is to build a symbolic execution engine for a small pipeline DSL, used to partition the input space into equivalence classes and generate test cases for each class. Existing tooling (e.g. an SMT solver, an existing symbolic execution library) may be used.

Production deps already in `pyproject.toml`: `z3-solver` (SMT backend) and `crosshair-tool` (Python symbolic execution library). Dev deps: `pytest`, `pytest-cov`, `mypy` (strict), `ruff`.

Layout is `src/pathcover/` for the package and `tests/` for tests (configured via `[tool.poetry] packages` and `[tool.pytest.ini_options]` in `pyproject.toml`).

## Pipeline model

We define a pipeline as a sequence of processing steps over a record. The input record is x, the output is y, so we have:

f(x) = f_1(f_2(f_3(f_4(x))))

as a pipeline with 4 steps (f is the pipeline function).

The $f_i$ are computable functions written in a subset of Python. They manipulate dicts (i.e. take dict as input and dict as output). For simplicity, these functions can only contain:

1. Variable assignment/reassignment;
2. If statements;
3. For loops;
4. Arithmetic operations.

Dicts can be transformed by adding, removing, or renaming fields. The user can also add customized subdicts (i.e. the structure of the dict can change).

## User function contract

Pathcover wraps CrossHair (see `src/pathcover/cover.py`). For CrossHair to symbolically explore *values* inside the input record rather than its *key set*, each pipeline step must annotate input and output as a `TypedDict` (nested TypedDicts are supported).

A loose annotation like `dict[str, int]` causes CrossHair to enumerate possible key sets and produce mostly KeyError paths — looks like "lots of coverage" but is garbage. If you see many `PathSummary`s with `exc=KeyError`, the user almost certainly forgot to use `TypedDict`.

### PEP 563 (`from __future__ import annotations`) caveat

`_compose` resolves stringified annotations via `typing.get_type_hints`, so user modules that opt into PEP 563 *generally* work — see `tests/test_future_annotations.py`. But CrossHair's symbolic exploration is brittle here: when a TypedDict field is a parameterised generic (e.g. `items: list[Item]`), PEP 563 causes the inner element type to be unresolvable during exploration, and any `for ... in x["items"]:` loop collapses to a single empty-list path.

Concretely:
- TypedDict fields of plain types (`int`, `bool`, nested TypedDicts): PEP 563 is fine.
- TypedDict fields that are parameterised generics (`list[T]`, `dict[K, V]`, etc.) being *iterated*: drop the `from __future__ import annotations` in the user module.

`examples/order_pricing_demo.py` uses PEP 563 (no list fields). `examples/cart_invoicing_demo.py` deliberately does *not* (it iterates `list[Item]`).

- Strive for simplicity. Ask questions when you need clarity rather than guessing.
- Follow TDD _religiously_: red → green → refactor. Never skip the REFACTOR step.

## Tooling

- Use the `pathcover` conda env for all dependency installation and command execution. Poetry is installed inside that env (`poetry.toml` sets `virtualenvs.create = false` so Poetry reuses the conda env instead of building its own venv).
- Manage dependencies with Poetry. Split dev and production dependencies correctly (`poetry add <pkg>` for prod, `poetry add --group dev <pkg>` for dev).

## Commands

All commands assume the `pathcover` conda env is active (or prefix with `conda run -n pathcover --no-capture-output`):

- Install / sync deps: `poetry install`
- Run tests: `pytest`
- Run a single test: `pytest tests/test_cover.py::test_cover_handles_nested_typeddict_inputs`
- Coverage: `pytest --cov=pathcover --cov-report=term-missing`
- Lint: `ruff check .`
- Format: `ruff format .`
- Typecheck: `mypy` (strict mode is on; new code must type-check clean)

# pet-converter-refactor

Pet unit converter (weight, length, temperature): refactoring of a legacy monolith (exam project).

- **v1** is the intentionally messy baseline: one file, `converter.py`. It is kept in Git history and marked with the tag `v1` (`git checkout v1` shows it).
- **v2** is the refactored version: the package `pet_converter/`, covered by tests and protected by a Quality Gate.

## What the converter does

- Three categories: weight (kg, g, lb, oz), length (cm, m, in, ft), temperature (c, f).
- Weight and length cannot be negative, temperature can.
- The result is rounded to 4 decimals and shown with a decimal comma and thousands separators.
- Every successful conversion is saved to the history (memory and `history.txt`).

## Structure (v2)

| Module | Responsibility |
|---|---|
| `units.py` | Unit data tables and the Strategy pattern: `FactorConversion`, `TemperatureConversion` |
| `service.py` | Parsing, validation, conversion and formatting; no `input()` / `print()` |
| `storage.py` | History storage (file access uses `with`) |
| `cli.py` | Menu; the only module that uses `input()` and `print()`; commands are dispatched through a dict |
| `__main__.py` | Entry point |

## Run

```
python -m pet_converter
```

## Tests

```
python -m pytest -q
```

38 test cases (pytest): conversions for every category, rounding, number format, invalid input, negative values, history, and the whole menu flow through injected input and output. The application is a command line tool, not a web service, so Playwright E2E tests do not apply.

## Linting and formatting

Rules are in `pyproject.toml`: Ruff `E, F, I, UP, B, SIM, C90` plus `ANN` (type hints), maximum complexity 10.

```
python -m ruff check .
python -m ruff format --check .
```

## Quality Gate (pre-commit hook)

The hook blocks a commit when `ruff check`, `ruff format --check` or `pytest` fails.

Install it once after cloning:

```
python scripts/install_hooks.py
```

This copies `scripts/pre-commit` to `.git/hooks/pre-commit`. The hook uses the interpreter from `.venv` when it exists.

## Metrics: was (v1) / now (v2)

| Metric | Was (v1) | Now (v2) |
|---|---|---|
| Ruff warnings, rules `E,F,I,UP,B,SIM,C90` | 19 | 0 |
| Ruff warnings, project config (with `ANN`) | 34 | 0 |
| Pylint messages (docstring checks `C0114, C0115, C0116, R0903` disabled) | 19 | 0 |
| Max cyclomatic complexity (radon) | 20 | 4 |
| Average cyclomatic complexity (radon) | 7.5 (B) | 1.7 (A) |
| Longest function | 54 lines | 18 lines |
| Modules (`.py` files) | 1 | 6 |
| Lines of code | 134 | 296 (split into 6 files) |
| `ruff format --check` | fails | passes |
| Tests | 0 | 38 |
| Type hints | none | all functions in `pet_converter` |

Commands used:

```
ruff check . --select E,F,I,UP,B,SIM,C90
radon cc pet_converter -s -a
pylint pet_converter --disable=C0114,C0115,C0116,R0903
```

Note: v2 has no docstrings on most functions, so Pylint with default settings reports missing-docstring messages for it.

## Git flow

Work was done through GitHub Issues, one branch and one Pull Request per issue:

| Issue | Branch |
|---|---|
| #1 pytest safety net | `test/safety-net` |
| #2 split the God module, data tables and Strategy | `refactor/data-driven-units` |
| #3 Ruff and type hints | `chore/ruff-types` |
| #4 Quality Gate and README metrics | `ci/pre-commit-hook` |

## Behavior check

v1 and v2 give the same result and the same output line for 20,000 random inputs (all categories and units, valid and invalid amounts).

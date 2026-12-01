---
name: code-style
description: DIPY code style that pre-commit and review enforce (keyword-only defaults, numpy docstrings, ruff, codespell), plus the commands to check or fix it. Use when writing or editing Python in a DIPY checkout, when a pre-commit hook fails, or when asked to check or fix code style.
metadata:
  invokes: ""
---

# Code style

The repo's `.pre-commit-config.yaml` and `ruff.toml` win over this file. Hooks auto-fix formatting, import order, quotes, line length and line endings; the rules below are what they miss or cannot fix.

## Mode
`fix` (from `develop`, or asked to fix): edit until clean. `check` (from `review`, or asked to check): report only.

## Rules
1. Signatures: required parameters, bare `*`, then every defaulted parameter. Nothing after `*` lacks a default; no `*` when nothing has a default. Good: `def fit(data, mask, *, axis=-1):`. Bad: `def fit(data, axis=-1):`, `def fit(data, *, axis):`.
   - Exempt: parameters before `/`, lambdas, dunders other than `__init__`, `__new__`, `__call__`, and files the `enforce-pep3102-defaults` hook excludes (`doc/`, `dipy/workflows/`, tests).
   - `# pep3102: ignore` only when a protocol or third-party callback passes arguments positionally; name it in the output.
   - Existing public parameter made keyword-only: add `@warning_for_keywords()` from `dipy.utils.deprecator`.
2. Numpy docstrings on every function, private included: parameters in signature order, defaulted ones `name : type, optional`, required ones never `optional`, no default values written in the text.
3. No mutable defaults; default to `None`. Imports at module top only. Aliases `np`, `nib`, `npt`, `sp`.

## Steps
1. FILES = files the caller named, else `git diff --name-only HEAD` plus `git ls-files --others --exclude-standard`, minus deleted files. PY = their `.py` files. PEP = PY minus paths the `enforce-pep3102-defaults` hook's `exclude` matches.
2. `fix`: `pre-commit run --files FILES` until it passes, fixing by hand what it cannot. Without pre-commit: `ruff check --fix PY`, `ruff format PY`, `python tools/check_pep3102.py PEP`, `codespell FILES`. Never install packages.
3. `check`: `ruff check --no-fix PY`, `ruff format --check PY`, `python tools/check_pep3102.py PEP`, `codespell FILES`.
4. Both: `ruff check --isolated --select D417 --config "lint.pydocstyle.convention='numpy'" PY`, then read changed signatures and docstrings against rules 1-2 (hooks miss required keyword-only parameters and `optional`).
5. A missing tool is `not run: <tool> missing`, never passed.

## Output
Each command with pass/fail, then `path:line: rule <n>: problem: fix` per problem; `fix` also lists changed files. Clean: `Style clean`.

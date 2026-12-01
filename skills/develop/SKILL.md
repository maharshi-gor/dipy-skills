---
name: develop
description: Implement a feature or bug fix in the current repository test-first, by clarifying the task, reusing existing code, writing failing tests, coding to the pre-commit style, pruning what the task does not need, and updating affected tutorials and API-change notes. Use when asked to add, fix or change code.
metadata:
  invokes: clarify develop/reuse develop/module-functions test-design code-style prune check-tutorials api-changes code-map
---

# Develop

## Invokes
- `clarify` (invoke skill `clarify`): first; no code until requirements have nothing open.
- `reuse` (read `reuse/SKILL.md`): per requirement, before writing code.
- `module-functions` (read `module-functions/SKILL.md`): `write` mode while writing any method in a class.
- `test-design` (invoke skill `test-design`): `write` mode before the code; its budgets after.
- `code-style` (invoke skill `code-style`): rules while writing; `fix` mode after `prune`.
- `prune` (invoke skill `prune`): `apply` mode on your diff with the `clarify` requirements.
- `check-tutorials` (invoke skill `check-tutorials`): `update` mode on your diff.
- `api-changes` (invoke skill `api-changes`): `write` mode on your diff.
- `code-map` (invoke skill `code-map`): after adding a public function or parameter.

## Steps
1. Run `clarify`; ask its open questions and wait.
2. Run `reuse` per requirement and follow its decision.
3. Red: run `test-design` in `write` mode; the new tests must fail for the expected reason.
4. Green: write the smallest code that makes them pass, to the `code-style` rules and `module-functions` in `write` mode. Change a test only when the test itself is wrong, and say so.
5. Run `prune` in `apply` mode, then `code-style` in `fix` mode on changed files.
6. Run `check-tutorials` in `update` mode and `api-changes` in `write` mode.
7. Run the changed modules' tests: `python -m pytest -q --durations=0 <test files>`. All pass and each test is within its `test-design` budget.
8. Added a public function or parameter: run `code-map`.

## Output
Requirements, red then green test output, changed files, reuse decision, prune `Size` and `Ask` lines, style result, tutorial and API-change results.

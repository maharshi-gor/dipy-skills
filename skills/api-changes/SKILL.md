---
name: api-changes
description: Decide whether a change alters a DIPY public API as last released (signature, default, return type, shape, dtype, values, warnings, CLI options) and write or check its entry in doc/api_changes.rst. Use when a change touches a public function, class, parameter or CLI, or when asked whether an API-change entry is needed.
metadata:
  invokes: ""
---

# API changes

## Mode
`write` (from `develop`): add or fix entries. `check` (from `review`, or asked to check): never edit.

## Steps
1. `git fetch upstream --tags` (on failure use local tags and say so). RELEASE = first tag of `git tag --list --sort=-v:refname` matching `^[0-9]+\.[0-9]+\.[0-9]+$`.
2. CANDIDATES = changed names not starting with `_` and outside `tests/`, plus `run` options in `dipy/workflows/`. Drop those that `git show RELEASE:<path>` lacks: unreleased code needs no entry, even if it changed since.
3. Compare each candidate with RELEASE. An entry is needed for any signature change (parameter added, removed, renamed, reordered, made keyword-only, default changed), any change in return type, shape, dtype or values, raised errors or warnings, CLI options, and deprecations or removals. Identical results from a faster or refactored body need none.
4. `write`: SECTION = `DIPY <v> changes`, where `<v>` = `version` in `pyproject.toml` without the `.devN` suffix. If it is missing, add it above the newest section, underlined with `-` to its length.
5. Under SECTION, use the bold subpackage header already there (`**Align**`, `**Core**`, `**Reconstruction**`, `**Workflows**` ...), else add `**<Subpackage>**`. If a bullet for the same symbol exists, edit it.
6. Bullet: double-backtick names, what changed, who is affected, how to migrate. When the call spelling changes, show old and new calls in `::` literal blocks. Wrap at 88 columns like the rest of the file.
7. `check`: report each candidate that needs an entry and has none, and each entry that misstates the change.

## Output
`Release: <tag>`, then one line per candidate: `<symbol>: <change>: entry needed|added at doc/api_changes.rst:<line>|none (<reason>)`.

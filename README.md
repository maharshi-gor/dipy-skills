# Hierarchical agent skills

Small [agentskills.io](https://agentskills.io/specification) skills. Each one declares which other skills it invokes while doing its job. Some invoke nothing and only provide information.

## Layout

```
skills/
  api-changes/SKILL.md               top-level, invokes project
  check-tutorials/SKILL.md           top-level, invokes project
  clarify/SKILL.md                   top-level, invokes project code-map
  code-map/SKILL.md                  top-level, invokes nothing (does work, no deps)
  code-style/SKILL.md                top-level, invokes project (rules + style commands)
  graphics/SKILL.md                  top-level, invokes project shaders gpu-performance visual-check (FURY only)
  gpu-performance/SKILL.md           top-level, invokes project (FURY only)
  laconic-docstrings/SKILL.md        top-level, invokes nothing
  no-obvious-comments/SKILL.md       top-level, invokes project
  project/SKILL.md                   top-level, info-only; dipy.md and fury.md hold per-project values
  shaders/SKILL.md                   top-level, invokes project (FURY only)
  visual-check/SKILL.md              top-level, invokes project (FURY only)
  develop/SKILL.md                   top-level, invokes project clarify develop/reuse develop/module-functions develop/public-api test-design code-style prune laconic-docstrings no-obvious-comments check-tutorials api-changes graphics code-map
  develop/reuse/SKILL.md             nested in develop, invokes code-map
  develop/module-functions/SKILL.md  nested in develop, invokes develop/public-api
  develop/public-api/SKILL.md        nested in develop, invokes project
  prune/SKILL.md                     top-level, invokes nothing
  review/SKILL.md                    top-level, invokes project develop/reuse develop/module-functions develop/public-api review/placement test-design code-style laconic-docstrings no-obvious-comments prune check-tutorials api-changes graphics
  review/placement/SKILL.md          nested in review, invokes project code-map
  test-design/SKILL.md               top-level, invokes project test-design/render-tests
  test-design/render-tests/SKILL.md  nested in test-design, invokes project (FURY only)
  pr-prepare/SKILL.md                top-level, invokes review pr-prepare/commit-style
  pr-prepare/commit-style/SKILL.md   nested in pr-prepare, info-only (reads project values)
  pr-submit/SKILL.md                 top-level, invokes project pr-prepare pr-prepare/commit-style
templates/SKILL.md
scripts/check_skills.py
README.md
```

## Invoke graph

```mermaid
graph TD
  develop --> project
  develop --> clarify
  develop --> reuse["develop/reuse"]
  develop --> modfn["develop/module-functions"]
  develop --> pubapi["develop/public-api"]
  develop --> test-design
  develop --> code-style
  develop --> prune
  develop --> laconic-docstrings
  develop --> no-obvious-comments
  develop --> check-tutorials
  develop --> api-changes
  develop --> graphics
  develop --> code-map
  clarify --> project
  clarify --> code-map
  reuse --> code-map
  modfn --> pubapi
  placement --> code-map
  review --> reuse
  review --> modfn
  review --> pubapi
  review --> placement["review/placement"]
  review --> test-design
  review --> code-style
  review --> laconic-docstrings
  review --> no-obvious-comments
  review --> prune
  review --> check-tutorials
  review --> api-changes
  review --> graphics
  review --> project
  graphics --> project
  graphics --> shaders
  graphics --> gpu-performance
  graphics --> visual-check
  test-design --> render-tests["test-design/render-tests"]
  api-changes --> project
  check-tutorials --> project
  code-style --> project
  no-obvious-comments --> project
  pubapi --> project
  placement --> project
  commit-style --> project
  pr-submit --> project
  pr-prepare --> review
  pr-prepare --> commit-style["pr-prepare/commit-style (info)"]
  pr-submit --> pr-prepare
  pr-submit --> commit-style
```

## Rules

1. Top-level `skills/<name>/` is an entry point: a user or another vertical starts from it directly. Agents discover only these.
2. Nested `skills/<owner>/<name>/` belongs to the owner's vertical and only makes sense inside it. It is not discovered and is reached by path. Other skills may still reference it by path, e.g. `review` invokes `develop/reuse`.
3. Default to flat. Nest a skill only when it is meaningless outside its owner. When people want to start from a nested skill directly, move it to the top level; `scripts/check_skills.py` then lists every reference to fix.
4. `metadata.invokes` is a space-separated list of skill paths relative to `skills/`, e.g. `code-map` or `develop/reuse`. Use `""` when the skill invokes nothing (info-only or self-contained).
5. The body has a `## Invokes` section with one bullet per entry: the `` `name` `` in backticks, then how to load it.
   - Top-level target: "invoke skill `<name>`".
   - Nested target: "read `<path>/SKILL.md`", where the path is relative to this skill's folder.
   - Skills with empty `invokes` leave the section out.
6. Folder name equals `name`. Names are unique across the whole tree.
7. Each `SKILL.md` is at most 40 lines. There are no invoke cycles, and every nested skill is invoked by at least one skill. `scripts/check_skills.py` enforces rules 4-8.
8. Project-specific values live in `skills/project/<pkg>.md`: a key table referenced in skills as `$KEY`, and `## <skill>` sections referenced as "the profile's `<skill>` section". Every profile has the same keys and sections (`none` when nothing applies). A skill using either invokes `project`. `SKIP` lists skill paths a project does not use.

## Add a skill

1. Decide top-level or nested (rule 3).
2. Copy `templates/SKILL.md` to `skills/<name>/SKILL.md` or `skills/<owner>/<name>/SKILL.md`.
3. Set `name` to the folder name.
4. Fill `invokes` and the `## Invokes` bullets, or set `invokes: ""` and delete the section.
5. Run `python scripts/check_skills.py`.

## Install

### omp

Add the repo's `skills` folder to `~/.omp/agent/config.yml`:

```yaml
skills:
  customDirectories:
    - C:/Users/magor/devel/grg/dipy-skills/skills
```

New top-level skills appear automatically; nested ones stay private.

### Claude Code

Run this from the repo root:

```powershell
$t = "$HOME\.claude\skills"
New-Item -ItemType Directory -Force -Path $t | Out-Null
Get-ChildItem .\skills -Directory | ForEach-Object {
  New-Item -ItemType Junction -Path (Join-Path $t $_.Name) -Target $_.FullName
}
```

Nested skills come along inside their owner's junction, so relative paths like `../develop/reuse/SKILL.md` resolve.

---
name: check-tutorials
description: Find DIPY tutorials (doc/examples scripts and doc/interfaces CLI pages) whose code, printed values, figures, saved files or prose change because of a code change, then update or flag them. Use when a change touches a public function, class, parameter, default, output or CLI option, or when asked which tutorials a change affects.
metadata:
  invokes: ""
---

# Check tutorials

Tutorials download data and CI does not run them; judge from source. Run one only when the user asks.

## Mode
`update` (from `develop`): edit affected tutorials. `report` (from `review`, or asked to check): never edit.

## Steps
1. DIFF = what the caller named, else `git diff HEAD` plus untracked files. SYMBOLS = public names (and their parameters) whose signature, default, return type, shape, dtype, values, warnings or CLI options DIFF changes, renames or removes.
2. For each symbol: `git grep -n -w <name> -- doc/examples doc/interfaces`. For a parameter, search only files that call its function. For a workflow class, also search its CLI name (`dipy_<x>`).
3. Read each hit with the cells around it until the result is printed, plotted, saved or described. Classify:
   - `breaks`: the call errors or now warns (removed or renamed name, argument now keyword-only passed positionally);
   - `outcome`: printed values, shapes, figures, saved files, or prose and quoted numbers describing them change;
   - `unchanged`: drop it.
4. `update`: fix the call (pass by name, new name) and rewrite prose to the new behavior. A quoted number you cannot derive without running: list it as `needs run` and ask the user.
5. `report`: each hit is a finding for the PR author.

## Output
`<path>:<line>: <symbol>: breaks|outcome: <what changes>: updated|needs run|<suggested edit>`. None: `No tutorials affected`.

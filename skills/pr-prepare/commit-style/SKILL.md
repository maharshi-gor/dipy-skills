---
name: commit-style
description: Commit message rules with the CODE prefix list, summary length and tone. Use when writing or checking a commit message or PR title.
metadata:
  invokes: ""
---

# Commit style

Info only. Nothing to run.

Format: `CODE: Summary`. Imperative mood, capital letter after the colon, at most 72 chars, no trailing period, never just an issue number.

| CODE | Use for |
| - | - |
| BF | bug fix |
| RF | refactoring |
| NF | new feature |
| BW | backward compatibility |
| OPT | optimization |
| CI | continuous integration |
| MNT | maintenance or release |
| DOC | documentation |
| TEST | tests |
| STYLE | formatting, whitespace |

Body is optional: at most 2 short lines saying why. No AI trailers, no emoji.

Example: `BF: Avoid NaN in CSD response when FA mask is empty`

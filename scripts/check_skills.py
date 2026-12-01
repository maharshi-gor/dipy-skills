"""Validate skills/ and print the invoke tree.

Usage: python scripts/check_skills.py [skills_dir]
Checks: frontmatter, name == folder, unique names, invokes targets exist and are
named in the body, no cycles, every nested skill is invoked, max 40 lines.
"""

import pathlib
import re
import sys

import yaml

NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
FM_RE = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)
MAX_LINES = 40


def load(root):
    skills, errors = {}, []
    for f in sorted(root.rglob("SKILL.md")):
        key = f.parent.relative_to(root).as_posix()
        text = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        m = FM_RE.match(text)
        if not m:
            errors.append(f"{key}: missing YAML frontmatter")
            continue
        fm = yaml.safe_load(m.group(1)) or {}
        name = fm.get("name", "")
        desc = fm.get("description", "")
        meta = fm.get("metadata") or {}
        if name != f.parent.name:
            errors.append(f"{key}: name '{name}' must equal folder name")
        if not (NAME_RE.fullmatch(str(name)) and len(name) <= 64):
            errors.append(f"{key}: invalid name '{name}'")
        if not (isinstance(desc, str) and 1 <= len(desc) <= 1024 and "Use when" in desc):
            errors.append(f"{key}: description must be 1-1024 chars and contain 'Use when'")
        if not all(isinstance(v, str) for v in meta.values()):
            errors.append(f"{key}: metadata values must be strings")
        if len(text.splitlines()) > MAX_LINES:
            errors.append(f"{key}: over {MAX_LINES} lines")
        skills[key] = {"name": name, "body": m.group(2), "invokes": str(meta.get("invokes", "")).split()}
    return skills, errors


def find_cycle(skills):
    state = {}

    def visit(key, path):
        state[key] = 1
        for t in skills[key]["invokes"]:
            if t not in skills:
                continue
            if state.get(t) == 1:
                return path + [t]
            if t not in state:
                cycle = visit(t, path + [t])
                if cycle:
                    return cycle
        state[key] = 2
        return None

    for key in skills:
        if key not in state:
            cycle = visit(key, [key])
            if cycle:
                return cycle
    return None


def check(skills):
    errors, seen, invoked = [], {}, set()
    for key, s in skills.items():
        if s["name"] in seen:
            errors.append(f"{key}: duplicate name, also at {seen[s['name']]}")
        seen[s["name"]] = key
        for t in s["invokes"]:
            invoked.add(t)
            if t not in skills:
                errors.append(f"{key}: invokes unknown skill '{t}'")
            elif f"`{skills[t]['name']}`" not in s["body"]:
                errors.append(f"{key}: invokes '{t}' but body never mentions `{skills[t]['name']}`")
    for key in skills:
        if "/" in key and key not in invoked:
            errors.append(f"{key}: nested skill is not invoked by any skill")
    cycle = find_cycle(skills)
    if cycle:
        errors.append("cycle: " + " -> ".join(cycle))
    return errors


def show(skills, key, depth):
    print("  " * depth + key)
    for t in skills[key]["invokes"]:
        show(skills, t, depth + 1)


def main():
    default = pathlib.Path(__file__).resolve().parent.parent / "skills"
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else default
    skills, errors = load(root)
    errors += check(skills)
    if errors:
        for e in errors:
            print("ERROR", e)
        return 1
    for key in sorted(k for k in skills if "/" not in k):
        show(skills, key, 0)
    print(f"OK {len(skills)} skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())

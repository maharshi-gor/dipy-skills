"""Validate skills/ and print the invoke tree.

Usage: python scripts/check_skills.py [skills_dir]
Checks: frontmatter, name == folder, unique names, invokes targets exist and are
named in the body, no cycles, every nested skill is invoked, max 40 lines, profiles in
skills/project/ share keys and sections, every $KEY and profile section a skill names
exists, skills using them invoke project, SKIP names real skills.
"""

import pathlib
import re
import sys

import yaml

NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
FM_RE = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)
MAX_LINES = 40
PROFILE_DIR = "project"
KEY_RE = re.compile(r"^\| `([A-Z][A-Z0-9_]*)` \| (.+) \|$", re.M)
SECTION_RE = re.compile(r"^## (\S+)$", re.M)
REF_RE = re.compile(r"\$([A-Z][A-Z0-9_]*)")
SECTION_REF_RE = re.compile(r"the profile's `([a-z0-9-]+)` section")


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


def load_profiles(root):
    profiles = {}
    for f in sorted(p for p in (root / PROFILE_DIR).glob("*.md") if p.name != "SKILL.md"):
        text = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        profiles[f.name] = (dict(KEY_RE.findall(text)), set(SECTION_RE.findall(text)))
    return profiles


def check_profiles(skills, profiles):
    if not profiles:
        return []
    errors = []
    (ref_name, (ref_keys, ref_sections)), *rest = profiles.items()
    for name, (keys, sections) in rest:
        for k in sorted(set(keys) ^ set(ref_keys)):
            errors.append(f"{PROFILE_DIR}/{name}: key {k} must be in both {name} and {ref_name}")
        for s in sorted(sections ^ ref_sections):
            errors.append(f"{PROFILE_DIR}/{name}: section '{s}' must be in both {name} and {ref_name}")
    names = {s["name"] for s in skills.values()}
    for s in sorted(ref_sections - names):
        errors.append(f"{PROFILE_DIR}/{ref_name}: section '{s}' is not a skill name")
    for name, (keys, _) in profiles.items():
        for t in re.findall(r"`([^`]+)`", keys.get("SKIP", "")):
            if t not in skills:
                errors.append(f"{PROFILE_DIR}/{name}: SKIP names unknown skill '{t}'")
    for key, s in skills.items():
        if key == PROFILE_DIR:
            continue
        refs = set(REF_RE.findall(s["body"]))
        for r in sorted(refs - set(ref_keys)):
            errors.append(f"{key}: ${r} is not a key in {PROFILE_DIR}/*.md")
        for sec in sorted(set(SECTION_REF_RE.findall(s["body"])) - ref_sections):
            errors.append(f"{key}: profile section '{sec}' does not exist")
        uses = refs or SECTION_REF_RE.search(s["body"])
        if uses and PROFILE_DIR not in s["invokes"]:
            errors.append(f"{key}: uses project values but does not invoke '{PROFILE_DIR}'")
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
    profiles = load_profiles(root)
    errors += check_profiles(skills, profiles)
    if errors:
        for e in errors:
            print("ERROR", e)
        return 1
    for key in sorted(k for k in skills if "/" not in k):
        show(skills, key, 0)
    print(f"OK {len(skills)} skills, {len(profiles)} profiles")
    return 0


if __name__ == "__main__":
    sys.exit(main())

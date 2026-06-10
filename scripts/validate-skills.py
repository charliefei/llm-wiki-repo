#!/usr/bin/env python3
"""
validate-skills.py — validate .claude/skills/ against the agentskills.io spec.

Spec reference: https://agentskills.io/specification

Checks each skill directory for:
  • Contains a SKILL.md file
  • Frontmatter with required fields: name, description
  • name matches the parent directory name
  • name is 1-64 chars, lowercase alphanumeric + hyphens, no leading/trailing/-- hyphens
  • description is 1-1024 chars

Usage:
    python scripts/validate-skills.py
    python scripts/validate-skills.py --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def validate_skills_dir(skills_dir: Path) -> list[dict]:
    issues: list[dict] = []
    if not skills_dir.exists():
        issues.append({
            "skill": str(skills_dir),
            "code": "MISSING_SKILLS_DIR",
            "message": f"no skills directory at {skills_dir}",
        })
        return issues

    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        skill_name = entry.name
        skill_md = entry / "SKILL.md"

        if not skill_md.exists():
            issues.append({
                "skill": skill_name,
                "code": "MISSING_SKILL_MD",
                "message": f"skill '{skill_name}' has no SKILL.md (agentskills.io requires it)",
            })
            continue

        text = skill_md.read_text(encoding="utf-8")
        m = FRONTMATTER_RE.match(text)
        if not m:
            issues.append({
                "skill": skill_name,
                "code": "MISSING_FRONTMATTER",
                "message": "SKILL.md has no YAML frontmatter",
            })
            continue
        fm = m.group(1)

        # name field
        name_m = re.search(r"^name:\s*(\S+)\s*$", fm, re.MULTILINE)
        if not name_m:
            issues.append({
                "skill": skill_name,
                "code": "MISSING_NAME",
                "message": "frontmatter missing required 'name' field",
            })
        else:
            name = name_m.group(1)
            if name != skill_name:
                issues.append({
                    "skill": skill_name,
                    "code": "NAME_MISMATCH",
                    "message": f"name '{name}' does not match directory name '{skill_name}'",
                })
            if len(name) > 64:
                issues.append({
                    "skill": skill_name,
                    "code": "NAME_TOO_LONG",
                    "message": f"name is {len(name)} chars (max 64)",
                })
            if not NAME_RE.fullmatch(name):
                issues.append({
                    "skill": skill_name,
                    "code": "NAME_INVALID",
                    "message": f"name '{name}' must be lowercase alphanumeric + hyphens, no leading/trailing/-- hyphens",
                })

        # description field — accept block scalar (multi-line) or scalar
        desc_scalar = re.search(r"^description:\s*(.+?)\n(?=[a-z_-]+:|$)", fm, re.MULTILINE | re.DOTALL)
        desc_block = re.search(r"^description:\s*\|\s*\n((?:[ \t]+.+\n?)+)", fm, re.MULTILINE)
        desc_text = None
        if desc_block:
            # strip leading 2-space indent typical of block scalars
            desc_text = re.sub(r"^ {2}", "", desc_block.group(1), flags=re.MULTILINE).strip()
        elif desc_scalar:
            desc_text = desc_scalar.group(1).strip()
        if not desc_text:
            issues.append({
                "skill": skill_name,
                "code": "MISSING_DESCRIPTION",
                "message": "frontmatter missing required 'description' field",
            })
        else:
            if len(desc_text) > 1024:
                issues.append({
                    "skill": skill_name,
                    "code": "DESCRIPTION_TOO_LONG",
                    "message": f"description is {len(desc_text)} chars (max 1024)",
                })
            if len(desc_text) < 1:
                issues.append({
                    "skill": skill_name,
                    "code": "DESCRIPTION_EMPTY",
                    "message": "description must not be empty",
                })

    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate skills against agentskills.io spec")
    parser.add_argument("--skills-dir", default=".claude/skills",
                        help="path to skills directory (default: .claude/skills)")
    parser.add_argument("--json", action="store_true", help="JSON output")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    skills_dir = (repo_root / args.skills_dir).resolve()

    issues = validate_skills_dir(skills_dir)
    errors = [i for i in issues if i["code"] not in {"NAME_TOO_LONG"}]  # all are errors for now

    if args.json:
        print(json.dumps({"errors": len(errors), "issues": issues}, indent=2))
    else:
        if not issues:
            print(f"OK — validated {len(list(skills_dir.iterdir()))} skills against agentskills.io spec")
        else:
            print(f"FAIL — {len(issues)} issue(s):")
            for i in issues:
                print(f"  {i['skill']}: {i['code']} — {i['message']}")

    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
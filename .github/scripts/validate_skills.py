#!/usr/bin/env python3
"""Validate skill metadata, directory names, and local Markdown links."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = ROOT / "skills"
DESCRIPTION_LIMIT = 1024
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)
NAME_FIELD = re.compile(r"(?m)^name:\s*['\"]?([^'\"\n]+?)['\"]?\s*$")
DESCRIPTION_FIELD = re.compile(r"(?m)^description:\s*(.*?)\s*$")
VALID_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_skill_metadata(path: Path) -> tuple[str | None, str | None]:
    text = path.read_text(encoding="utf-8")
    frontmatter = FRONTMATTER.match(text)
    if not frontmatter:
        return None, None
    metadata = frontmatter.group(1)
    name_match = NAME_FIELD.search(metadata)
    description_match = DESCRIPTION_FIELD.search(metadata)
    name = name_match.group(1).strip() if name_match else None
    description = description_match.group(1).strip() if description_match else None
    return name, description


def validate_links(markdown_path: Path) -> list[str]:
    errors = []
    text = markdown_path.read_text(encoding="utf-8")
    for match in MARKDOWN_LINK.finditer(text):
        target = match.group(1).strip().split()[0].strip("<>")
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue

        decoded_path = unquote(parsed.path)
        if decoded_path.startswith("/"):
            linked_path = ROOT / decoded_path.lstrip("/")
        else:
            linked_path = markdown_path.parent / decoded_path
        if not linked_path.exists():
            relative = markdown_path.relative_to(ROOT)
            errors.append(f"{relative}: broken local link: {target}")
    return errors


def main() -> int:
    errors = []
    if not SKILLS_DIR.is_dir():
        print("ERROR: skills/ directory is missing.")
        return 1

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for skill_dir in sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir()):
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
            continue

        name, description = parse_skill_metadata(skill_file)
        if name is None:
            errors.append(f"{skill_file.relative_to(ROOT)}: missing name in YAML frontmatter")
        elif not VALID_NAME.fullmatch(name):
            errors.append(f"{skill_file.relative_to(ROOT)}: name must be lowercase kebab-case: {name}")
        elif name != skill_dir.name:
            errors.append(
                f"{skill_file.relative_to(ROOT)}: name {name!r} does not match "
                f"directory {skill_dir.name!r}"
            )

        if description is None or not description:
            errors.append(f"{skill_file.relative_to(ROOT)}: missing description in YAML frontmatter")
        elif len(description) > DESCRIPTION_LIMIT:
            errors.append(
                f"{skill_file.relative_to(ROOT)}: description exceeds "
                f"{DESCRIPTION_LIMIT} characters ({len(description)})"
            )

        if len(skill_file.read_text(encoding="utf-8").splitlines()) > 500:
            errors.append(f"{skill_file.relative_to(ROOT)}: SKILL.md exceeds 500 lines")

        if f"skills/{skill_dir.name}" not in readme:
            errors.append(f"{skill_file.relative_to(ROOT)}: skill is not listed in README.md")

    for markdown_path in sorted(ROOT.rglob("*.md")):
        if ".git" not in markdown_path.parts:
            errors.extend(validate_links(markdown_path))

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("Skill validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

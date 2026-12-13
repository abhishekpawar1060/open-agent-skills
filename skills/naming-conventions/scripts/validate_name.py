#!/usr/bin/env python3
"""Check a name against common naming rules.

Usage: python validate_name.py <kind> <name>
"""

import re
import sys


RULES = {
    "azure-storage-account": (
        r"^[a-z0-9]{3,24}$",
        "3-24 chars, lowercase letters and digits only; globally unique",
    ),
    "azure-resource-group": (
        r"^[A-Za-z0-9_.()\-]{1,90}(?<!\.)$",
        "1-90 chars; letters, digits, _ . ( ) -; cannot end with a period",
    ),
    "s3-bucket": (
        r"^(?!.*\.\.)(?!\d+\.\d+\.\d+\.\d+$)[a-z0-9][a-z0-9.\-]{1,61}[a-z0-9]$",
        "3-63 chars; lowercase letters, digits, dots, hyphens; start/end alphanumeric; not an IP",
    ),
    "github-repo": (
        r"^[a-z0-9]+(-[a-z0-9]+)*$",
        "lowercase kebab-case; GitHub allows up to 100 chars",
    ),
    "snake-case": (
        r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$",
        "lowercase snake_case, starts with a letter",
    ),
    "kebab-case": (
        r"^[a-z0-9]+(-[a-z0-9]+)*$",
        "lowercase kebab-case",
    ),
    "aws-tag-key": (
        r"^(?!aws:)[a-z0-9]+(-[a-z0-9]+)*(:[a-z0-9]+(-[a-z0-9]+)*)*$",
        "lowercase words with hyphens, optional colon-separated prefix, not starting with aws:",
    ),
}


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in RULES:
        print(__doc__)
        print("Kinds:", ", ".join(sorted(RULES)))
        return 2

    kind, name = sys.argv[1], sys.argv[2]
    pattern, rule = RULES[kind]
    extra = None
    if kind == "github-repo" and len(name) > 100:
        extra = "longer than GitHub's 100-character limit"
    if kind == "s3-bucket" and not 3 <= len(name) <= 63:
        extra = "length must be 3-63"

    if re.fullmatch(pattern, name) and not extra:
        print(f"PASS  {kind}: {name}")
        return 0

    print(f"FAIL  {kind}: {name}\n      rule: {rule}")
    if extra:
        print(f"      {extra}")
    return 1


if __name__ == "__main__":
    sys.exit(main())

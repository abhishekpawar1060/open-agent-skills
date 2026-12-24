#!/usr/bin/env python3
"""Check a name against common naming rules.

Usage: python validate_name.py <kind> <name>
"""

import re
import sys


RULES = {
    "snake-case": (
        r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$",
        "lowercase snake_case, starts with a letter",
    ),
    "kebab-case": (
        r"^[a-z0-9]+(-[a-z0-9]+)*$",
        "lowercase kebab-case",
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
    if re.fullmatch(pattern, name) and not extra:
        print(f"PASS  {kind}: {name}")
        return 0

    print(f"FAIL  {kind}: {name}\n      rule: {rule}")
    if extra:
        print(f"      {extra}")
    return 1


if __name__ == "__main__":
    sys.exit(main())

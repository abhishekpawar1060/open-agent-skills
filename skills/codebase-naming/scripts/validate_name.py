#!/usr/bin/env python3
"""Check a project file, folder, or code identifier against naming rules.

Usage: python validate_name.py <kind> <name>
"""

from __future__ import annotations

import keyword
import re
import sys


GO_KEYWORDS = {
    "break", "case", "chan", "const", "continue", "default", "defer", "else",
    "fallthrough", "for", "func", "go", "goto", "if", "import", "interface",
    "map", "package", "range", "return", "select", "struct", "switch", "type",
    "var",
}

NEXT_SPECIAL_STEMS = {
    "page": {".js", ".jsx", ".ts", ".tsx"},
    "layout": {".js", ".jsx", ".ts", ".tsx"},
    "template": {".js", ".jsx", ".ts", ".tsx"},
    "loading": {".js", ".jsx", ".ts", ".tsx"},
    "error": {".js", ".jsx", ".ts", ".tsx"},
    "global-error": {".js", ".jsx", ".ts", ".tsx"},
    "forbidden": {".js", ".jsx", ".ts", ".tsx"},
    "unauthorized": {".js", ".jsx", ".ts", ".tsx"},
    "not-found": {".js", ".jsx", ".ts", ".tsx"},
    "default": {".js", ".jsx", ".ts", ".tsx"},
    "mdx-components": {".js", ".jsx", ".ts", ".tsx"},
    "route": {".js", ".ts"},
    "middleware": {".js", ".ts"},
    "proxy": {".js", ".ts"},
    "instrumentation": {".js", ".ts"},
    "instrumentation-client": {".js", ".ts"},
    "sitemap": {".xml", ".js", ".ts"},
    "robots": {".txt", ".js", ".ts"},
    "manifest": {".json", ".webmanifest", ".js", ".ts"},
    "icon": {".ico", ".jpg", ".jpeg", ".png", ".svg", ".js", ".ts", ".tsx"},
    "apple-icon": {".jpg", ".jpeg", ".png", ".js", ".ts", ".tsx"},
    "opengraph-image": {".jpg", ".jpeg", ".png", ".gif", ".js", ".ts", ".tsx"},
    "twitter-image": {".jpg", ".jpeg", ".png", ".gif", ".js", ".ts", ".tsx"},
}

SVELTE_SPECIAL_FILES = {
    "+page.svelte",
    "+page.ts",
    "+page.js",
    "+page.server.ts",
    "+page.server.js",
    "+layout.svelte",
    "+layout.ts",
    "+layout.js",
    "+layout.server.ts",
    "+layout.server.js",
    "+server.ts",
    "+server.js",
    "+error.svelte",
    "hooks.server.ts",
    "hooks.server.js",
    "hooks.client.ts",
    "hooks.client.js",
    "hooks.ts",
    "hooks.js",
}

EXPO_SPECIAL_FILES = {
    "_layout.tsx",
    "_layout.ts",
    "_layout.jsx",
    "_layout.js",
    "+not-found.tsx",
    "+not-found.ts",
    "+not-found.jsx",
    "+not-found.js",
    "+html.tsx",
    "+html.ts",
    "+html.jsx",
    "+html.js",
    "+native-intent.tsx",
    "+native-intent.ts",
    "+native-intent.jsx",
    "+native-intent.js",
    "+middleware.ts",
    "+middleware.js",
}

NEXT_SEGMENT_PATTERNS = (
    r"[a-z0-9]+(-[a-z0-9]+)*",  # kebab-case URL segment
    r"\[[a-zA-Z_][a-zA-Z0-9_]*\]",  # [param]
    r"\[\.\.\.[a-zA-Z_][a-zA-Z0-9_]*\]",  # [...param]
    r"\[\[\.\.\.[a-zA-Z_][a-zA-Z0-9_]*\]\]",  # [[...param]]
    r"\([a-z0-9]+(-[a-z0-9]+)*\)",  # (route-group)
    r"_[a-z0-9]+([-_][a-z0-9]+)*",  # _private-folder
    r"@[a-z0-9]+(-[a-z0-9]+)*",  # @slot
    r"(?:\(\.\)|\(\.\.\)|\(\.\.\)\(\.\.\)|\(\.\.\.\))[a-z0-9]+(-[a-z0-9]+)*",  # intercepting
)

RULES: dict[str, tuple[str, str]] = {
    "snake-case": (
        r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$",
        "lowercase snake_case starting with a letter",
    ),
    "kebab-case": (
        r"^[a-z0-9]+(-[a-z0-9]+)*$",
        "lowercase kebab-case without leading, trailing, or doubled hyphens",
    ),
    "pascal-case": (
        r"^[A-Z][a-zA-Z0-9]*$",
        "PascalCase starting with an uppercase ASCII letter (no underscores/hyphens)",
    ),
    "camel-case": (
        r"^[a-z][a-zA-Z0-9]*$",
        "camelCase starting with a lowercase ASCII letter (no underscores/hyphens)",
    ),
    "upper-snake-case": (
        r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$",
        "UPPER_SNAKE_CASE starting with an uppercase ASCII letter",
    ),
    "python-module": (
        r"^[a-z][a-z0-9]*(_[a-z0-9]+)*(\.py)?$",
        "lowercase snake_case Python module (optional .py), not a Python keyword",
    ),
    "python-package": (
        r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$",
        "lowercase Python package name without hyphens, not a Python keyword",
    ),
    "python-exception": (
        r"^[A-Z][a-zA-Z0-9]*Error$",
        "PascalCase exception class ending in 'Error' (PEP 8 / Ruff N818)",
    ),
    "react-component": (
        r"^[A-Z][a-zA-Z0-9]*(\.tsx)?$",
        "PascalCase React component symbol or .tsx filename",
    ),
    "react-hook": (
        r"^use[A-Z][a-zA-Z0-9]*(\.tsx?)?$",
        "camelCase React hook starting with 'use' + uppercase letter (optional .ts/.tsx)",
    ),
    "next-segment": (
        rf"^(?:{'|'.join(NEXT_SEGMENT_PATTERNS)})$",
        "Next.js App Router segment: kebab-case, [param], [...param], [[...param]], (group), _private, @slot, or (.)/(..)/(...) intercept",
    ),
    "nestjs-file": (
        r"^[a-z0-9]+(-[a-z0-9]+)*\.(module|controller|service|repository|dto|entity|guard|pipe|interceptor|filter|middleware|decorator|spec|e2e-spec)\.ts$",
        "kebab-case NestJS file with standard role suffix (e.g. users.controller.ts, create-user.dto.ts)",
    ),
    "vue-component": (
        r"^(?:App|[A-Z][a-z0-9]+(?:[A-Z][a-zA-Z0-9]*)+)(\.vue)?$",
        "multi-word PascalCase Vue component or .vue file (Vue style guide; App.vue exempt)",
    ),
    "vue-composable": (
        r"^use[A-Z][a-zA-Z0-9]*(\.ts)?$",
        "camelCase Vue composable starting with 'use' + uppercase letter (optional .ts)",
    ),
    "nuxt-api-route": (
        r"^(?:[a-z0-9]+(-[a-z0-9]+)*|\[[a-zA-Z_][a-zA-Z0-9_]*\]|\[\.\.\.[a-zA-Z_][a-zA-Z0-9_]*\]|\[\[[a-zA-Z_][a-zA-Z0-9_]*\]\])(?:\.(?:get|post|put|patch|delete|head|options))?\.ts$",
        "Nuxt server route filename (kebab-case or [param]) with optional HTTP method suffix + .ts",
    ),
    "rn-platform-file": (
        r"^(?:[A-Z][a-zA-Z0-9]*|[a-z0-9]+(-[a-z0-9]+)*|_layout)\.(?:ios|android|native|web)\.(?:tsx?|jsx?)$",
        "React Native / Expo platform-specific file (<Name>.<ios|android|native|web>.<ts|tsx|js|jsx>)",
    ),
    "go-package": (
        r"^[a-z][a-z0-9]*$",
        "short lowercase Go package name without underscores, hyphens, or uppercase letters",
    ),
    "go-file": (
        r"^[a-z][a-z0-9]*(_[a-z0-9]+)*\.go$",
        "lowercase snake_case Go source or _test.go file",
    ),
    "java-class-file": (
        r"^[A-Z][a-zA-Z0-9]*\.java$",
        "PascalCase Java source file matching its primary public type",
    ),
    "dotnet-interface": (
        r"^I[A-Z][a-zA-Z0-9]*(\.cs)?$",
        "PascalCase C# interface starting with 'I' + uppercase letter (optional .cs)",
    ),
}

SPECIAL_KINDS = {"next-special-file", "svelte-special-file", "expo-special-file"}


def validate(kind: str, name: str) -> tuple[bool, str, str | None]:
    if kind == "next-special-file":
        if name == "favicon.ico":
            return True, "exact Next.js metadata file", None
        if "." in name:
            stem, ext = name.rsplit(".", 1)
            ext = f".{ext}"
            allowed = NEXT_SPECIAL_STEMS.get(stem)
            if allowed and ext in allowed:
                return True, f"valid Next.js special file ({stem}{ext})", None
        return (
            False,
            "must be a recognized lowercase Next.js App Router special or metadata file (e.g. page.tsx, layout.tsx, route.ts, proxy.ts)",
            None,
        )

    if kind == "svelte-special-file":
        if name in SVELTE_SPECIAL_FILES:
            return True, "valid SvelteKit reserved routing/hooks file", None
        return (
            False,
            "must be a recognized SvelteKit reserved file (e.g. +page.svelte, +page.server.ts, +layout.svelte, +server.ts, hooks.server.ts, hooks.ts)",
            None,
        )

    if kind == "expo-special-file":
        if name in EXPO_SPECIAL_FILES:
            return True, "valid Expo Router reserved file", None
        return (
            False,
            "must be a recognized Expo Router reserved file (_layout.tsx, +not-found.tsx, +html.tsx, +native-intent.tsx, +middleware.ts)",
            None,
        )

    pattern, rule = RULES[kind]
    if not re.fullmatch(pattern, name):
        return False, rule, None

    if kind in {"python-module", "python-package"}:
        stem = name[:-3] if name.endswith(".py") else name
        if keyword.iskeyword(stem):
            return False, rule, f"'{stem}' is a reserved Python keyword"

    if kind == "go-package" and name in GO_KEYWORDS:
        return False, rule, f"'{name}' is a reserved Go keyword"

    return True, rule, None


def main() -> int:
    supported = sorted([*RULES.keys(), *SPECIAL_KINDS])
    if len(sys.argv) != 3 or sys.argv[1] not in supported:
        print(__doc__)
        print("Kinds:", ", ".join(supported))
        return 2

    kind, name = sys.argv[1], sys.argv[2]
    ok, rule, extra = validate(kind, name)
    if ok:
        print(f"PASS  {kind}: {name}")
        return 0

    print(f"FAIL  {kind}: {name}\n      rule: {rule}")
    if extra:
        print(f"      note: {extra}")
    return 1


if __name__ == "__main__":
    sys.exit(main())

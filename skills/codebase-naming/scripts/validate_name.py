#!/usr/bin/env python3
"""Check one project file, folder, or code identifier against naming rules.

Usage: python validate_name.py <kind> <name>

PASS  exit 0  valid; read any note
WARN  exit 0  works, but deviates from the usual style
FAIL  exit 1  the language or framework rejects, ignores, or misreads it
"""

from __future__ import annotations

import keyword
import re
import sys
from typing import Optional, Tuple


PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
Result = Tuple[str, str, Optional[str]]  # status, rule, note

GO_KEYWORDS = {
    "break", "case", "chan", "const", "continue", "default", "defer", "else",
    "fallthrough", "for", "func", "go", "goto", "if", "import", "interface",
    "map", "package", "range", "return", "select", "struct", "switch", "type",
    "var",
}

# Go's internal/syslist: a trailing _GOOS, _GOARCH or _GOOS_GOARCH constrains a file.
GO_OS = {
    "aix", "android", "darwin", "dragonfly", "freebsd", "hurd", "illumos",
    "ios", "js", "linux", "nacl", "netbsd", "openbsd", "plan9", "solaris",
    "wasip1", "windows", "zos",
}
GO_ARCH = {
    "386", "amd64", "amd64p32", "arm", "armbe", "arm64", "arm64be", "loong64",
    "mips", "mipsle", "mips64", "mips64le", "mips64p32", "mips64p32le", "ppc",
    "ppc64", "ppc64le", "riscv", "riscv64", "s390", "s390x", "sparc",
    "sparc64", "wasm",
}

STDLIB_MODULES = getattr(sys, "stdlib_module_names", frozenset())  # Python 3.10+

IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
SNAKE = r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*"
KEBAB = r"[a-z0-9]+(?:-[a-z0-9]+)*"
PASCAL = r"[A-Z][a-zA-Z0-9]*"
CAMEL = r"[a-z][a-zA-Z0-9]*"
LOOSE = r"[A-Za-z0-9_-]+"  # any casing or separator that is safe in a filename

JS = {".js", ".ts"}
UI = {".js", ".jsx", ".ts", ".tsx"}
NEXT_SPECIAL_STEMS = {
    "page": UI, "layout": UI, "template": UI, "loading": UI, "error": UI,
    "global-error": UI, "forbidden": UI, "unauthorized": UI, "not-found": UI,
    "global-not-found": UI, "default": UI, "mdx-components": UI, "route": UI,
    "middleware": JS, "proxy": JS, "instrumentation": JS,
    "instrumentation-client": JS,
    "sitemap": JS | {".xml"},
    "robots": JS | {".txt"},
    "manifest": JS | {".json", ".webmanifest"},
    "icon": JS | {".ico", ".jpg", ".jpeg", ".png", ".svg", ".tsx"},
    "apple-icon": JS | {".jpg", ".jpeg", ".png", ".tsx"},
    "opengraph-image": JS | {".jpg", ".jpeg", ".png", ".gif", ".tsx"},
    "twitter-image": JS | {".jpg", ".jpeg", ".png", ".gif", ".tsx"},
}
NEXT_NOTES = {
    "global-not-found": "experimental; requires globalNotFound in next.config",
    "middleware": "Next.js 16+ deprecates it; use proxy.ts for new code unless the Edge runtime is needed",
    "proxy": "Next.js 16+ only; use middleware.ts on 15 and earlier",
}

SVELTE_SPECIAL = re.compile(
    r"\+(?:page|layout)(?:@.*)?\.svelte"
    r"|\+error\.svelte"
    r"|\+(?:page|layout)(?:\.server)?\.[tj]s"
    r"|\+server\.[tj]s"
    r"|hooks(?:\.server|\.client)?\.[tj]s"
    r"|instrumentation\.server\.[tj]s"
    r"|app\.html|error\.html"
)

EXPO_SPECIAL = re.compile(
    r"(?:_layout|\+not-found|\+html|\+native-intent)\.[tj]sx?|\+middleware\.[tj]s"
)
EXPO_LOOKALIKES = {
    "layout", "not-found", "html", "native-intent", "middleware", "route", "api",
}
EXPO_RESERVED_ROUTES = {"assets", "manifest", "inspector"}
EXPO_PARAM = r"\[(?:\.\.\.)?[A-Za-z0-9_-]+\]"

NEST_ROLES = {
    "module", "controller", "service", "repository", "dto", "input", "entity",
    "guard", "pipe", "interceptor", "filter", "middleware", "decorator",
    "gateway", "resolver", "interface", "strategy", "schema", "enum", "config",
    "provider", "providers",
}

NITRO_EXT = r"\.(?:[mc]?[tj]s|[tj]sx)"
NITRO_METHODS = {
    "connect", "delete", "get", "head", "options", "patch", "post", "put", "trace",
}
URL_EXTENSIONS = {"xml", "json", "txt", "csv", "ics", "rss", "atom", "html", "pdf", "webmanifest"}


def match(pattern: str, text: str) -> bool:
    return re.fullmatch(pattern, text) is not None


def strict(pattern: str, rule: str):
    """A kind where the requested casing is itself the rule."""
    return lambda name: (PASS if match(pattern, name) else FAIL, rule, None)


def stdlib_note(stem: str) -> str | None:
    if stem in STDLIB_MODULES and not stem.startswith("__"):
        return "shadows a stdlib module; breaks imports if placed at an import root (Ruff A005)"
    return None


def python_module(name: str) -> Result:
    rule = "lowercase snake_case Python module (optional .py), not a Python keyword"
    stem = name[:-3] if name.endswith(".py") else name
    if name.endswith(".py") and match(r"\d{4}_[a-z0-9_]+", stem):
        return PASS, rule, "Django migration only; not importable with a normal import statement"
    if not match(IDENT, stem):
        return FAIL, rule, "not a valid Python identifier, so it cannot be imported"
    if keyword.iskeyword(stem):
        return FAIL, rule, f"'{stem}' is a reserved Python keyword"
    if stem in {"__init__", "__main__"} or match(rf"_?{SNAKE}", stem):
        return PASS, rule, stdlib_note(stem)
    return WARN, rule, "importable, but not snake_case (PEP 8 / Ruff N999)"


def python_package(name: str) -> Result:
    rule = "lowercase Python package name without hyphens, not a Python keyword"
    if not match(IDENT, name):
        return FAIL, rule, "not a valid Python identifier, so it cannot be imported"
    if keyword.iskeyword(name):
        return FAIL, rule, f"'{name}' is a reserved Python keyword"
    if match(rf"_?{SNAKE}", name):
        return PASS, rule, stdlib_note(name)
    return WARN, rule, "importable, but not lowercase (PEP 8 / Ruff N999)"


def python_exception(name: str) -> Result:
    rule = "PascalCase exception class ending in 'Error' (PEP 8 / Ruff N818)"
    if match(r"[A-Z][a-zA-Z0-9]*Error", name):
        return PASS, rule, None
    if not match(IDENT, name) or keyword.iskeyword(name):
        return FAIL, rule, "not a valid Python class name"
    return WARN, rule, None


def react_component(name: str) -> Result:
    rule = "PascalCase component symbol, or a PascalCase / kebab-case .tsx, .jsx or .js filename"
    file = re.fullmatch(r"(.+?)(?:\.(?:test|spec|stories))?\.(tsx|jsx|js)", name)
    if file:
        stem = file[1]
        if match(PASCAL, stem) or match(KEBAB, stem):
            return PASS, rule, None
        if match(LOOSE, stem):
            return WARN, rule, "the filename works; the exported component must still be PascalCase"
        return FAIL, rule, None
    if match(PASCAL, name):
        return PASS, rule, None
    if match(r"[A-Z][A-Za-z0-9_]*", name):
        return WARN, rule, None
    return FAIL, rule, "JSX treats a lowercase tag as an HTML element" if match(IDENT, name) else None


def react_hook(name: str) -> Result:
    rule = "hook symbol 'use' + uppercase letter or digit, or a useName / use-name .ts, .tsx, .js or .jsx filename"
    file = re.fullmatch(r"(.+?)(?:\.(?:test|spec))?\.[tj]sx?", name)
    if file:
        stem = file[1]
        if match(r"use[A-Z0-9][a-zA-Z0-9]*", stem) or match(rf"use-{KEBAB}", stem):
            return PASS, rule, None
        if match(LOOSE, stem):
            return WARN, rule, "the filename works; the exported hook must still be 'use' + uppercase letter or digit"
        return FAIL, rule, None
    if match(r"use[A-Z0-9][a-zA-Z0-9]*", name):
        return PASS, rule, None
    if match(r"use[A-Z0-9][A-Za-z0-9_]*", name):
        return WARN, rule, None
    return FAIL, rule, "react-hooks/rules-of-hooks does not recognize it as a hook" if match(IDENT, name) else None


def next_segment(name: str) -> Result:
    rule = (
        "Next.js App Router folder: kebab-case, [param], [...param], [[...param]], "
        "(group), _private, @slot, or an (.)/(..)/(...) intercept marker before a segment"
    )
    # Intercept markers wrap another URL segment, static or dynamic.
    marker = re.match(r"(?:\(\.\.\)\(\.\.\)|\(\.{1,3}\))", name)
    if marker:
        target = name[marker.end():]
        if not target or target[0] in "(@_":
            return FAIL, rule, "an intercept marker must be followed by a URL segment, e.g. (.)photos or (.)[id]"
        return next_segment(target)
    if re.search(r"\.(?:[mc]?[jt]s|[jt]sx)$", name):
        return FAIL, rule, "this is a filename; use next-special-file or react-component"
    if "[" in name or "]" in name:
        param = re.fullmatch(r"\[(?:\.\.\.)?([^\[\].]+)\]|\[\[\.\.\.([^\[\].]+)\]\]", name)
        if not param:
            note = "brackets must wrap the whole segment"
            if match(r"\[\[[^\[\].]+\]\]", name):
                note = "optional route parameters are not supported; use [[...param]] or a separate page"
            return FAIL, rule, note
        key = param[1] or param[2]
        if match(IDENT, key):
            return PASS, rule, None
        return (WARN, rule, f"params['{key}'] is not a plain property name") if match(LOOSE, key) else (FAIL, rule, None)
    if name.startswith("(") and name.endswith(")"):
        if match(LOOSE, name[1:-1]):
            return PASS, rule, None
        return (WARN if match(r"[^()]+", name[1:-1]) else FAIL), rule, None
    if name.startswith("@"):
        slot = name[1:]
        if match(CAMEL, slot):
            return PASS, rule, None
        if match(LOOSE, slot):
            return WARN, rule, f"the layout receives this slot as the prop '{slot}'; prefer camelCase"
        return FAIL, rule, None
    if name.startswith("_"):
        return (PASS if match(LOOSE, name[1:]) else FAIL), rule, None
    if name.startswith("%5F"):
        status, _, note = next_segment(name[3:])
        return status, rule, note or "%5F gives a URL segment that starts with an underscore"
    if match(rf"\.?{KEBAB}(?:\.{KEBAB})*", name):
        return PASS, rule, None
    if not name.strip(".") or re.search(r"[()?#*:<>|\"\s]", name):
        return FAIL, rule, None
    return WARN, rule, "routable, but not a kebab-case URL segment"


def next_special_file(name: str) -> Result:
    rule = (
        "recognized lowercase Next.js special or metadata file "
        "(e.g. page.tsx, layout.tsx, route.ts, proxy.ts, icon1.png)"
    )
    if name == "favicon.ico" or match(r"(?:opengraph|twitter)-image\d?\.alt\.txt", name):
        return PASS, rule, None
    if match(r"(?:_app|_document|_error|404|500)\.[tj]sx?", name):
        return PASS, rule, "Pages Router (pages/) only; it has no meaning in app/"
    stem, dot, ext = name.rpartition(".")
    ext = dot + ext
    base = re.sub(r"^(icon|apple-icon|opengraph-image|twitter-image)\d$", r"\1", stem)
    allowed = NEXT_SPECIAL_STEMS.get(base)
    if not allowed:
        return FAIL, rule, None
    if ext in allowed:
        return PASS, rule, NEXT_NOTES.get(base)
    if base in {"page", "layout"} and ext in {".md", ".mdx"}:
        return PASS, rule, "needs the extension listed in pageExtensions in next.config"
    if ext in {".jsx", ".tsx"}:
        return WARN, rule, f"the Next.js docs do not list {ext} for {base}"
    return FAIL, rule, None


def expo_special_file(name: str) -> Result:
    rule = (
        "Expo Router reserved file (_layout.tsx, +not-found.tsx, +html.tsx, "
        "+native-intent.tsx, +middleware.ts, <route>+api.ts) or a dynamic route ([param].tsx)"
    )
    if match(r".+\.(?:ios|android|native|web)\.[tj]sx?", name):
        return rn_platform_file(name)
    if EXPO_SPECIAL.fullmatch(name):
        return PASS, rule, None
    if match(r"_sitemap\.[tj]sx?", name):
        return PASS, rule, "replaces the built-in sitemap route"
    file = re.fullmatch(r"(.*?)(\+api)?\.[tj]sx?", name)
    if not file:
        return FAIL, rule, None
    stem, api = file[1], file[2]
    if match(EXPO_PARAM, stem):
        return PASS, rule, None
    if not match(LOOSE, stem) or stem.startswith("_"):
        return FAIL, rule, None
    if api:
        if match(KEBAB, stem):
            return PASS, rule, None
        return WARN, rule, "routable, but not a kebab-case URL segment"
    if stem.lower() in EXPO_LOOKALIKES:
        return FAIL, rule, "missing the Expo prefix or suffix, so it becomes an ordinary screen"
    if stem == "index":
        return PASS, rule, None
    if stem in EXPO_RESERVED_ROUTES or stem.startswith("expo-dev-plugins"):
        return WARN, rule, f"/{stem} is intercepted by Metro or Expo Router at the top level; choose another name"
    return WARN, rule, f"not a reserved file; Expo Router serves it as the ordinary route /{stem}"


def rn_platform_file(name: str) -> Result:
    rule = "<Name>.<ios|android|native|web>.<ts|tsx|js|jsx> (PascalCase, camelCase, kebab-case, _layout or [param])"
    file = re.fullmatch(r"(.+)\.(?:ios|android|native|web)\.[tj]sx?", name)
    if not file:
        return FAIL, rule, None
    stem = file[1]
    if stem.endswith("+api"):
        return FAIL, rule, "API routes cannot have a platform suffix"
    if stem in {"+html", "+middleware"}:
        return FAIL, rule, f"{stem} runs only on the web server and has no platform variants"
    if stem == "_layout" or any(match(p, stem) for p in (PASCAL, CAMEL, KEBAB, EXPO_PARAM)):
        return PASS, rule, None
    if stem.lower() != "_layout" and match(r"\+(?:not-found|native-intent)|[A-Za-z0-9_.-]+", stem):
        return WARN, rule, None
    return FAIL, rule, None


def nestjs_file(name: str) -> Result:
    rule = (
        "kebab-case NestJS file with a role suffix "
        "(e.g. users.controller.ts, create-user.dto.ts, users.service.spec.ts)"
    )
    if name in {"main.ts", "index.ts"}:
        return PASS, rule, None
    file = re.fullmatch(r"([A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*)\.ts", name)
    if not file:
        return FAIL, rule, None
    stem, *suffixes = file[1].split(".")
    is_test = bool(suffixes) and suffixes[-1] in {"spec", "e2e-spec"}
    roles = suffixes[:-1] if is_test else suffixes
    if not match(KEBAB, stem):
        return WARN, rule, "the file compiles, but Nest CLI names are kebab-case"
    if not suffixes:
        return WARN, rule, "no role suffix"
    if len(roles) > 1 or any(role not in NEST_ROLES for role in roles):
        return WARN, rule, f"'.{'.'.join(roles)}' is not a standard Nest role suffix; fine if the repo uses it"
    return PASS, rule, None


def vue_component(name: str) -> Result:
    rule = "multi-word PascalCase component, or a multi-word PascalCase / kebab-case .vue filename (App exempt)"
    is_file = name.endswith(".vue")
    stem = re.sub(r"(?:\.(?:client|server|global))?\.vue$", "", name)
    if is_file:
        if stem in {"app", "error", "index", "default"}:
            return PASS, rule, "Nuxt-defined name (app.vue, error.vue, pages/ or layouts/)"
        if match(r"\[(?:\.\.\.)?[A-Za-z0-9_-]*\]|\[\[[A-Za-z0-9_-]+\]\]", stem) and stem != "[]":
            return PASS, rule, "Nuxt pages/ route only"
    if stem == "App":
        return PASS, rule, None
    single = "single-word name; can collide with HTML elements (fine for Nuxt pages/, layouts/ and prefixed components/ subfolders)"
    if match(PASCAL, stem):
        # Acronym-aware split: QRCode -> QR, Code; VBtn -> V, Btn.
        words = re.findall(r"[A-Z]+[0-9]*(?![a-z])|[A-Z][a-z0-9]*", stem)
        return (PASS, rule, None) if len(words) > 1 else (WARN, rule, single)
    if is_file and match(KEBAB, stem):
        return (PASS, rule, None) if "-" in stem else (WARN, rule, single)
    if match(LOOSE if is_file else IDENT, stem):
        return WARN, rule, None
    return FAIL, rule, None


def vue_composable(name: str) -> Result:
    rule = "composable 'use' + uppercase letter or digit, or a useName / use-name .ts or .js filename"
    file = re.fullmatch(r"(.+?)(?:\.(?:test|spec))?\.m?[tj]s", name)
    stem = file[1] if file else name
    if match(r"use[A-Z0-9][a-zA-Z0-9]*", stem) or (file and match(rf"use-{KEBAB}", stem)):
        return PASS, rule, None
    if match(LOOSE if file else IDENT, stem):
        return WARN, rule, None
    return FAIL, rule, None


def nuxt_api_route(name: str) -> Result:
    rule = (
        "Nuxt server route: kebab-case, [param], [...param] or [...], with optional "
        ".<method> and .dev/.prod/.prerender, then .ts/.js/.mjs"
    )
    file = re.fullmatch(rf"(.+?){NITRO_EXT}", name)
    if not file:
        return FAIL, rule, None
    stem = file[1]
    if "[[" in stem:
        return FAIL, rule, "server routes have no optional parameters; [[param]] works in pages/ only"
    stem = re.sub(r"(?<=.)\.(?:dev|prod|prerender)$", "", stem)
    stem = re.sub(rf"(?<=[^.])\.(?:{'|'.join(sorted(NITRO_METHODS))})$", "", stem)
    if match(r"\[\.\.\.\]|\[(?:\.\.\.)?[A-Za-z0-9_]+\]", stem):
        return PASS, rule, None
    if "[" in stem or "]" in stem:
        if match(r"(?:[A-Za-z0-9_.-]|\[[A-Za-z0-9_]+\])+", stem):
            return WARN, rule, "parameter mixed with literal text; test that it matches"
        return FAIL, rule, None
    literal = re.fullmatch(rf"{KEBAB}((?:\.{KEBAB})*)", stem)
    if literal:
        parts = literal[1].split(".")[1:]
        if not parts or parts[-1] in URL_EXTENSIONS:
            return PASS, rule, None
        return WARN, rule, f"'.{parts[-1]}' is not an HTTP method; it is served literally as /{stem} for all methods"
    if match(r"[A-Za-z0-9_.-]+", stem) and stem.strip("."):
        last = stem.rpartition(".")[2]
        if "." in stem and last.lower() in NITRO_METHODS:
            return WARN, rule, f"method suffixes are lowercase; '.{last}' is served literally for all methods"
        return WARN, rule, "routable, but not a kebab-case URL segment"
    return FAIL, rule, None


def svelte_special_file(name: str) -> Result:
    rule = (
        "recognized SvelteKit reserved file (e.g. +page.svelte, +page@.svelte, "
        "+layout.server.ts, +server.ts, hooks.server.ts, params.ts)"
    )
    if SVELTE_SPECIAL.fullmatch(name):
        return PASS, rule, None
    if match(r"params\.[tj]s", name):
        return PASS, rule, "SvelteKit 3+ only (src/params.ts); earlier versions use src/params/<matcher>.ts"
    if match(r"(?:[A-Za-z0-9_-]+\.)?remote\.[tj]s", name):
        return PASS, rule, "remote functions module; errors unless experimental.remoteFunctions is enabled"
    module = re.fullmatch(r"([A-Za-z0-9_-]+)\.svelte\.[tj]s", name)
    if module and module[1].lower() not in {"page", "layout", "error", "server", "hooks"}:
        return PASS, rule, "Svelte 5 runes module, not a route file"
    return FAIL, rule, None


def go_package(name: str) -> Result:
    rule = "short lowercase Go package name without underscores, hyphens, or uppercase letters"
    if name in GO_KEYWORDS:
        return FAIL, rule, f"'{name}' is a reserved Go keyword"
    if match(r"[a-z][a-z0-9]*", name):
        return PASS, rule, None
    if match(r"[a-z][a-z0-9]*_test", name):
        return PASS, rule, "black-box test package; only in *_test.go files"
    if match(IDENT, name) and name != "_":
        return WARN, rule, "compiles, but is not idiomatic Go"
    return FAIL, rule, None


def go_constraint_note(name: str) -> str | None:
    """Mirror go/build: only the part after the first '_' and before the first '.' counts."""
    parts = name.split(".", 1)[0].split("_")[1:]
    if parts and parts[-1] == "test":
        parts.pop()
    if not parts:
        return None
    last = parts[-1]
    if last == "unix":
        return "_unix is not an implicit build constraint; add //go:build unix"
    if last in GO_OS:
        return f"implicit build constraint GOOS={last}; rename if the file is not platform-specific"
    if last in GO_ARCH:
        goos = f"GOOS={parts[-2]} " if len(parts) > 1 and parts[-2] in GO_OS else ""
        return f"implicit build constraint {goos}GOARCH={last}; rename if the file is not platform-specific"
    return None


def go_file(name: str) -> Result:
    rule = "lowercase snake_case Go source, _test.go, or generated (.pb.go) file"
    if name.startswith(("_", ".")):
        return FAIL, rule, "the go tool ignores files that start with '_' or '.'"
    if match(r".+[._-](?:spec|test)\.go", name) and not name.endswith("_test.go"):
        return FAIL, rule, "go test does not run it and it is built into the package; use <target>_test.go"
    if match(rf"{SNAKE}(?:\.[a-z0-9_]+)*\.go", name):
        return PASS, rule, go_constraint_note(name)
    if match(r"[A-Za-z0-9_.-]+\.go", name):
        return WARN, rule, go_constraint_note(name) or "compiles, but is not the usual Go filename style"
    return FAIL, rule, None


def java_class_file(name: str) -> Result:
    rule = "PascalCase Java source file matching its primary public type"
    if name in {"package-info.java", "module-info.java"} or match(rf"{PASCAL}\.java", name):
        return PASS, rule, None
    if match(rf"{IDENT}\.java", name):
        return WARN, rule, "compiles if the public type has exactly this name"
    return FAIL, rule, None


def dotnet_interface(name: str) -> Result:
    rule = "PascalCase C# interface starting with 'I' + uppercase letter (optional .cs)"
    if match(r"I[A-Z][a-zA-Z0-9]*(?:\.cs)?", name):
        return PASS, rule, None
    if match(rf"{IDENT}|[A-Za-z0-9_.-]+\.cs", name):
        return WARN, rule, "compiles; the I prefix is a convention enforced only by analyzers"
    return FAIL, rule, None


KINDS = {
    "snake-case": strict(SNAKE, "lowercase snake_case starting with a letter"),
    "kebab-case": strict(KEBAB, "lowercase kebab-case without leading, trailing, or doubled hyphens"),
    "pascal-case": strict(PASCAL, "PascalCase starting with an uppercase ASCII letter (no underscores/hyphens)"),
    "camel-case": strict(CAMEL, "camelCase starting with a lowercase ASCII letter (no underscores/hyphens)"),
    "upper-snake-case": strict(
        r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*", "UPPER_SNAKE_CASE starting with an uppercase ASCII letter"
    ),
    "python-module": python_module,
    "python-package": python_package,
    "python-exception": python_exception,
    "react-component": react_component,
    "react-hook": react_hook,
    "next-segment": next_segment,
    "next-special-file": next_special_file,
    "expo-special-file": expo_special_file,
    "rn-platform-file": rn_platform_file,
    "nestjs-file": nestjs_file,
    "vue-component": vue_component,
    "vue-composable": vue_composable,
    "nuxt-api-route": nuxt_api_route,
    "svelte-special-file": svelte_special_file,
    "go-package": go_package,
    "go-file": go_file,
    "java-class-file": java_class_file,
    "dotnet-interface": dotnet_interface,
}


def validate(kind: str, name: str) -> Result:
    if "/" in name or "\\" in name:
        return FAIL, "one file, folder, or identifier name", "pass a single name, not a path"
    return KINDS[kind](name)


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in KINDS:
        print(__doc__)
        print("Kinds:", ", ".join(sorted(KINDS)))
        return 2

    kind, name = sys.argv[1], sys.argv[2]
    status, rule, note = validate(kind, name)
    print(f"{status}  {kind}: {name}")
    if status != PASS:
        print(f"      rule: {rule}")
    if note:
        print(f"      note: {note}")
    return 1 if status == FAIL else 0


if __name__ == "__main__":
    sys.exit(main())

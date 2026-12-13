# Files and folders

## Rules

- Use lowercase kebab-case for files and folders, except for language or tool
  conventions.
- Avoid spaces and special characters that complicate shell commands or URLs.
- Use ASCII for portability.
- Keep names short but descriptive; avoid `final`, `final2`, `new`, and `copy`.
- Use the real lowercase extension.

## Dates

Use ISO 8601 so names sort correctly: `2026-12-13`.

```text
2026-12-13-team-meeting-notes.md
invoice-acme-2026-12.pdf
```

## Versions

Prefer version control over suffixes. If a suffix is unavoidable, use
`report-v1.2.0.docx`.

## Language conventions

| Ecosystem | Convention |
| --- | --- |
| Python modules | `snake_case.py` |
| Java/C# classes | `PascalCase` |
| React components | `PascalCase.jsx` |
| Shell scripts | `kebab-case.sh` |
| Community files | `README.md`, `LICENSE`, `CONTRIBUTING.md` |
| Config files | Tool-defined names |

## Folder structure

- Group by purpose rather than file type as projects grow.
- Keep nesting shallow, roughly three or four levels.
- Avoid environment, secret, or personal names in folder names.

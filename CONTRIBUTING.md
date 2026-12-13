# Contributing

Thanks for helping! This repository contains reusable Agent Skills, each living
in `skills/<skill-name>/`.

## Add a new skill

1. Copy `template/` to `skills/<skill-name>/`.
2. Edit `SKILL.md`:
   - `name`: lowercase letters, numbers, and hyphens only; 1-64 characters;
     no leading, trailing, or doubled hyphens; it must equal the folder name.
   - `description`: 1-1024 characters. Explain what the skill does and when to
     use it, including trigger terms.
3. Keep `SKILL.md` under 500 lines. Put detailed material in `references/` and
   link to it from `SKILL.md`.
4. Add a row to the skills table in `README.md`.
5. Run `python .github/scripts/validate_skills.py`.
6. Open a pull request using the template.

## Improve an existing skill

- Cite official sources for any rule added or changed.
- Add an entry to `CHANGELOG.md` and bump `metadata.version` in the skill.

## Style

- Use plain Markdown, clear headings, short sentences, and practical examples.
- Never include secrets, credentials, or private company data.

## Conduct

By participating, you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

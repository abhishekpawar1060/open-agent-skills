# Repo conventions

## Skill folders

- Path: `skills/<skill-name>/SKILL.md`. Keep `skills/` flat without category
  subfolders.
- Name: lowercase kebab-case, 1-64 characters, equal to the `name:` field.
- Group related skills by prefix: `naming-*`, `git-*`, `cloud-*`, `db-*`.

## Inside a skill

```text
SKILL.md        required; under 500 lines
references/     detail loaded on demand; link each file from SKILL.md
scripts/        runnable helpers
assets/         templates and static files
```

Keep references one level deep from `SKILL.md`. Add a table of contents to
references over roughly 300 lines.

## Versioning

- Use semantic versioning per skill through `metadata.version`.
- Use Git tags for repository releases (`v0.1.0`).
- Record changes in `CHANGELOG.md`.

## Branches and reviews

- Protect `main`: require a pull request, passing CI, and one review.
- Use branch names such as `feat/<skill-name>`, `fix/<skill-name>-<topic>`, and
  `docs/<topic>`.
- Use Conventional Commit messages: `feat:`, `fix:`, `docs:`, and `chore:`.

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

## Skill quality

Skills in this collection should improve decisions in real work, not restate
generic advice or collect rules for their own sake. Give each skill a clear,
distinct job and include only guidance that changes what an agent should do.

- **Start with the user's task and local context.** Read relevant project
  guidance, conventions, and nearby examples before applying general advice.
- **Explain the decision boundary.** Say when a recommendation applies and
  when a heuristic is only a prompt to investigate. Keep language, platform,
  and project-specific choices conditional where they vary.
- **Use evidence.** Ground findings in a contract, source, observable behavior,
  or concrete maintenance cost. Separate confirmed problems from preferences
  and open questions.
- **Keep work proportionate.** Prefer focused changes that solve the request.
  Avoid speculative features, broad rewrites, unnecessary abstractions, and
  unrelated cleanup.
- **Preserve contracts and make verification honest.** Identify relevant
  behavior and compatibility constraints. State which checks were actually
  run and what remains unverified.
- **Disclose detail progressively.** Keep the entrypoint short; link references
  only when they add useful depth for a particular task.

Before adding a skill, explain how its job differs from existing skills. Before
adding a rule, ask what decision it improves, what evidence supports it, and
what boundary prevents it from causing unnecessary work.

## Versioning

- Use semantic versioning per skill through `metadata.version`.
- Use Git tags for repository releases (`v0.1.0`).
- Record changes in `CHANGELOG.md`.

## Branches and reviews

- Protect `main`: require a pull request, passing CI, and one review.
- Use branch names such as `feat/<skill-name>`, `fix/<skill-name>-<topic>`, and
  `docs/<topic>`.
- Use Conventional Commit messages: `feat:`, `fix:`, `docs:`, and `chore:`.

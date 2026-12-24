# open-agent-skills

A growing open-source collection of [Agent Skills](https://agentskills.io/specification)
(`SKILL.md`) for AI assistants: naming conventions, cloud, DevOps, databases,
and more.

Each skill is a self-contained folder under [`skills/`](skills/). Skills follow
the open Agent Skills format, so they work with compatible tools.

## Skills

| Skill | Category | Description | Status |
| --- | --- | --- | --- |
| [`database-naming`](skills/database-naming/) | Naming | Naming guidance for DynamoDB, MySQL, MongoDB, PostgreSQL, Redis, and Apache Kafka data and messaging objects. | Draft |
| [`codebase-naming`](skills/codebase-naming/) | Naming | Naming conventions for files, folders, and code identifiers across Python, TypeScript/JS, Go, Java, and C# projects. | Draft |
| [`clean-code`](skills/clean-code/) | Code Quality | Practical guidance for writing, refactoring, and reviewing maintainable code while respecting local conventions and behavior. | Draft |
| [`api-design`](skills/api-design/) | API Design | Design and review API contracts around consumer workflows, protocol semantics, security, and compatibility. | Draft |
| [`software-testing`](skills/software-testing/) | Testing | Choose, write, run, and review software tests across lifecycle stages and quality risks, including failure diagnosis. | Draft |

## Install a skill

Copy the skill's entire directory, including its `references/` and `scripts/`
directories, into the skill directory supported by your AI agent.

For Claude Code, use a project-level directory:

```text
your-project/
└── .claude/
    └── skills/
        └── database-naming/
            ├── SKILL.md
            ├── references/
            └── scripts/
```

For all projects, copy it into `~/.claude/skills/` instead. Other agents may use
a different location, such as `.agents/skills/`; consult their documentation.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before adding or updating a skill. The
repository validator runs locally with:

```bash
python .github/scripts/validate_skills.py
```

Repository conventions are documented in
[docs/repo-conventions.md](docs/repo-conventions.md).

## License

[MIT](LICENSE).

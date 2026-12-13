# GitHub repositories, branches, tags, topics

Sources:

- [Repository best practices](https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories)
- [Community profiles](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories)

## Repository names

- Prefer lowercase kebab-case.
- Use descriptive names rather than clever names.
- Allowed characters include letters, digits, hyphens, underscores, and periods;
  prefer hyphens.
- Avoid dates, personal names, and temporary version suffixes.
- Prefix repository families when useful, such as `terraform-<provider>-<module>`.
- Keep names under roughly 40 characters for readable URLs.

## Description and topics

- Use a one-line description of what the repository is and for whom.
- Keep descriptions under roughly 160 characters.
- Use lowercase, hyphenated topics for stack, purpose, and domain.

## Branches

| Type | Pattern | Example |
| --- | --- | --- |
| Default | `main` | `main` |
| Feature | `feat/<topic>` | `feat/azure-naming` |
| Fix | `fix/<topic>` | `fix/s3-bucket-length` |
| Docs | `docs/<topic>` | `docs/readme-install` |
| Release | `release/<version>` | `release/1.2.0` |

## Tags and releases

- Use semantic versioning with a `v` prefix: `v1.4.2`.
- Use forms such as `v1.5.0-rc.1` for pre-releases.

## Commit messages

```text
<type>(<scope>): <summary in imperative mood>
```

Common types are `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, and `ci`.

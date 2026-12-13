---
name: naming-conventions
description: Industry-standard naming conventions for cloud resources (Azure, AWS), GitHub repositories, databases, tables and columns, files and folders, and API endpoints. Use this skill whenever the user asks how to name, rename, or review the name of any resource, repository, bucket, storage account, VM, table, column, index, file, folder, branch, tag, or endpoint, or asks for a naming standard or policy.
license: MIT
metadata:
  version: "0.1.0"
---

# Naming Conventions

Produce names that are consistent, readable, valid for the target platform,
and easy to search. Always check platform limits before proposing a name.

## Workflow

1. Identify the target platform and object.
2. Read the matching reference below and load only what is needed.
3. Collect the components required by the pattern. State assumptions or ask once
   when essential information is missing.
4. Propose the name, show the pattern, and note applicable length, character,
   uniqueness, and scope constraints.
5. Follow an existing team convention unless it conflicts with a platform rule.

## Which reference to read

| Naming target | Read |
| --- | --- |
| Azure resources | `references/azure.md` |
| AWS resources and tags | `references/aws.md` |
| GitHub repositories, branches, tags, and topics | `references/github-repos.md` |
| Databases, schemas, tables, columns, indexes, and constraints | `references/database-and-tables.md` |
| Files and folders | `references/files-and-folders.md` |
| REST API paths, query parameters, and JSON fields | `references/api-endpoints.md` |

## Universal rules

- Use one case style per object type and apply it consistently.
- Prefer lowercase and avoid spaces or special characters.
- Names should describe what the object is or does.
- Use standard abbreviations and document them.
- Keep names within platform limits; shorten components without losing meaning.
- Never place secrets, personal data, or customer names in resource names.
- Use zero-padded instance numbers such as `001` when sorting matters.

## Output format

```text
Name:     <the name>
Pattern:  <pattern with components>
Checks:   <length / charset / scope notes>
```

## Validate a name

Run `scripts/validate_name.py` with a supported kind:

```bash
python scripts/validate_name.py <kind> <name>
```

Supported kinds are `azure-storage-account`, `azure-resource-group`,
`s3-bucket`, `github-repo`, `snake-case`, `kebab-case`, and `aws-tag-key`.
Platform rules change; confirm high-stakes names against official documentation.

---
name: database-naming
description: Consistent naming conventions for DynamoDB, MySQL, MongoDB, PostgreSQL, Redis, and Apache Kafka data objects and identifiers. Use this skill whenever the user asks how to name, rename, or review a database, schema, collection, table, field, index, constraint, Redis key, channel, stream, Kafka topic, consumer group, client, or related data object, or asks for a database or messaging naming standard.
license: MIT
metadata:
  version: "0.1.0"
---

# Database and Messaging Naming

Produce names that are consistent, readable, valid for the target platform,
and easy to search. Always check platform limits before proposing a name.

## Workflow

1. Identify the language, database platform, and object.
2. Read the matching reference below and load only what is needed.
3. Collect the components required by the pattern. State assumptions or ask once
   when essential information is missing.
4. Propose the name, show the pattern, and note applicable length, character,
   uniqueness, and scope constraints.
5. Follow an existing team convention unless it conflicts with a platform rule.

## Which reference to read

| Naming target | Read |
| --- | --- |
| DynamoDB tables, attributes, primary keys, and secondary indexes | `references/dynamodb.md` |
| MongoDB databases, collections, fields, and indexes | `references/mongodb.md` |
| PostgreSQL databases, schemas, tables, columns, and constraints | `references/postgresql.md` |
| MySQL databases, tables, columns, indexes, and constraints | `references/mysql.md` |
| Redis keys, data structures, channels, and ACL users | `references/redis.md` |
| Kafka topics, consumer groups, clients, Streams applications, and ecosystem naming | `references/kafka.md` |

## Universal rules

- Use one case style per object type and apply it consistently.
- Prefer lowercase and avoid spaces or special characters.
- Names should describe what the object is or does.
- Use standard abbreviations and document them.
- Keep names within platform limits; shorten components without losing meaning.
- Never place secrets or personal data in names.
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

Supported kinds are `snake-case` and `kebab-case`.
Database platform rules can change; confirm limits against current official documentation.

---
name: database-naming
description: Consistent naming conventions for DynamoDB, MySQL, MongoDB, PostgreSQL, Redis, and Apache Kafka data objects and identifiers. Use this skill whenever the user asks how to name, rename, or review a database, schema, collection, table, field, index, constraint, Redis key, channel, stream, Kafka topic, consumer group, client, or related data object, or asks for a database or messaging naming standard.
license: MIT
metadata:
  version: "0.2.0"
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

## Renaming

A rename does not carry everything derived from the old name. Find dependents
first (application SQL, views, routines, grants, dashboards). When old and new
code run together, use expand/contract: add the new name, write both, backfill,
move readers, drop the old name.

| Platform | What a rename leaves behind or blocks |
| --- | --- |
| PostgreSQL | Indexes, constraints, and owned sequences keep the old table name; rename them explicitly. Renaming a constraint also renames its index. |
| MySQL | Table-specific privileges do not follow; grant them again. `<table>_ibfk_*` foreign keys are renamed, custom foreign-key names are not. |
| MongoDB | Indexes and views cannot be renamed; drop and recreate them. |
| DynamoDB | Tables, indexes, and key attributes cannot be renamed; create new ones and migrate. |
| Redis | `RENAME` overwrites the target and needs the same slot in Cluster; migrate with dual writes. |
| Kafka | Topics cannot be renamed; follow the migration checklist in `references/kafka.md`. |

## Output format

```text
Name:     <the name>
Pattern:  <pattern with components>
Checks:   <length / charset / scope notes>
```

## Validate a name

Run `scripts/validate_name.py` (Python 3.9+, no dependencies) with the kind that
matches the object. Pass sibling names in one call so it can compare them:

```bash
python scripts/validate_name.py postgres-identifier fk_orders_billing_address_id fk_orders_shipping_address_id
python scripts/validate_name.py kafka-topic orders.created --existing orders_created
```

| Platform | Kinds |
| --- | --- |
| PostgreSQL | `postgres-table`, `postgres-column`, `postgres-schema`, `postgres-role`, `postgres-slot` (also for subscriptions that use the default slot name), `postgres-identifier` (indexes, constraints, anything else) |
| MySQL | `mysql-database`, `mysql-table`, `mysql-column`, `mysql-user` (also roles), `mysql-identifier` (indexes, constraints, anything else) |
| MongoDB | `mongodb-database`, `mongodb-collection`, `mongodb-namespace` (`<database>.<collection>`), `mongodb-field`, `mongodb-variable`, `atlas-cluster` |
| Redis | `redis-key` (also channels), `redis-function`, `redis-acl-user` |
| Kafka | `kafka-topic` |
| DynamoDB | `dynamodb-table`, `dynamodb-index`, `dynamodb-attribute`, `dynamodb-key-attribute` |
| Style only | `snake-case`, `kebab-case`: these know no platform limits, so a PASS does not mean the platform accepts the name |

Options: `--existing NAME...` compares with names already in the same scope;
`--sharded` applies the 235-byte limit to `mongodb-namespace`; `--atlas-flex`
applies the Atlas Free and Flex limits to `mongodb-database` and
`mongodb-namespace`.

- `FAIL` with `ERROR` (exit 1): the platform rejects or silently changes the
  name, or two names collide. Change it.
- `PASS` with `WARN` (exit 0): accepted, but reserved, needs quoting, or has a
  known hazard. Read the warnings; prefer another name for a new object.
- Exit 2: wrong kind or option.

The script never connects to a server. Platform rules can change; confirm limits
against current official documentation.

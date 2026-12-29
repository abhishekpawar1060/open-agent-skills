# PostgreSQL naming conventions

Use this reference for PostgreSQL databases, schemas, relations, columns,
constraints, indexes, routines, roles, and replication objects. PostgreSQL
enforces identifier rules, but most application naming patterns are team
conventions. Label the difference clearly and follow the project's established
style where one exists. The official links use PostgreSQL's current
documentation; check version-specific behavior against the server major version
in use.

## Identifier behavior and shared rules

- PostgreSQL identifiers are limited to 63 **bytes** by default (`NAMEDATALEN`
  is 64, including the terminating byte). Longer names are cut to
  63 bytes with only a NOTICE. In UTF-8,
  a multibyte character can use more than one byte, so do not estimate this
  limit by character count. Names that differ only after the retained bytes can
  collapse to the same identifier: `CREATE INDEX IF NOT EXISTS` then silently
  skips the second index. A custom PostgreSQL build can change the
  limit.
- Unquoted identifiers fold to lowercase. Quoted identifiers preserve case and
  become case-sensitive: `Foo`, `foo`, and `"Foo"` do not all resolve the same
  way. Prefer unquoted lowercase names to avoid requiring quotes in every
  query, migration, and tool.
- Identifiers begin with a letter or underscore; subsequent characters can be
  letters, underscores, digits, or `$`. For portability and easy tooling, use
  lowercase ASCII `snake_case`, and avoid `$` even though PostgreSQL accepts it.
- Avoid reserved keywords. Quoting can make a keyword usable as an identifier,
  but it creates a recurring quoting requirement. Use the PostgreSQL keyword
  list when a proposed name may conflict.
- Never name a column `user`. Unquoted `SELECT user` is `current_user`, so it
  silently returns the role name for every row instead of the column. Use
  `user_id` or `username`. For tables, `users` avoids the reserved word.
- Avoid names beginning with `pg_`. PostgreSQL reserves that prefix for system
  schemas, and recommends avoiding it for other objects to prevent conflicts
  with system catalog names. User-created schema and
  role names beginning with `pg_` are rejected.

## Databases, schemas, and relations

| Object | Scope or engine rule | Recommended pattern | Example |
| --- | --- | --- | --- |
| Database | Unique within a cluster; subject to the identifier byte limit. | `<app>_<environment>` | `orders_prod` |
| Schema | Object namespace within a database; names beginning `pg_` are reserved. | Domain or bounded context | `billing` |
| Table | Relation name within a schema. | Plural domain noun | `customers`, `order_items` |
| Join table | Same rules as tables. | Domain concept when meaningful; otherwise combine the related table names consistently. | `enrollments`, `roles_users` |
| View | Shares a schema's relation-name namespace with tables, indexes, sequences, materialized views, and other relations. | Domain noun; optional `vw_` prefix if the team wants the type visible. | `active_customers`, `vw_active_customers` |
| Materialized view | Same relation-name namespace as a regular view/table. | Optional `mv_` prefix if the team distinguishes stored results. | `mv_monthly_revenue` |
| Sequence | Relation name within a schema. | `<table>_<column>_seq` for standalone or explicit sequences. | `orders_id_seq` |
| Enum, domain, or composite type | Shares the schema's type namespace with every table's row type. | Singular `<entity>_<attribute>` | `order_status` |

A table and a type in one schema cannot share a name: a table `order_status`
and an enum `order_status` collide, a risk mainly with singular table names.

`postgres`, `template0`, and `template1` are created as built-in databases by
`initdb`; avoid using those existing database names for application databases.
Schemas let teams qualify and organize objects (`billing.invoices`). Choose
schemas to reflect useful ownership or domain boundaries; a schema per table
or a schema per environment is not a universal requirement. PostgreSQL's
`search_path` affects how unqualified object names resolve, so include schema
qualification when ambiguity or security boundaries matter.

Plural table names are a project convention, not a PostgreSQL rule. Use the
same convention throughout. For a many-to-many table, choose a stable order for
the component names or use a domain noun; do not alternate between both styles.

## Columns and keys

| Column purpose | Recommended pattern | Example |
| --- | --- | --- |
| Primary key | `id` for a single-column surrogate key, or a domain-specific key where it improves clarity | `id`, `invoice_number` |
| Foreign key | `<referenced_entity_singular>_id`, or `<role>_<entity>_id` | `customer_id`, `billing_address_id` |
| Boolean | Predicate prefix such as `is_`, `has_`, or `can_` | `is_active`, `has_verified_email` |
| Timestamp for an instant | `<event>_at` | `created_at`, `deleted_at` |
| Date-only value | `<event>_date` or a clear noun | `birth_date`, `due_date` |
| Count | `<subject>_count` | `item_count` |
| Aggregate total | `total_<subject>` | `total_amount` |
| Status | `<entity>_status` or `status` when the table context is clear | `order_status`, `status` |

The system column names `tableoid`, `xmin`, `xmax`, `cmin`, `cmax`, and `ctid`
cannot be used as user-defined column names, even when quoted. Do not use
`ctid` as a durable row identifier; it can change when rows are updated or
moved.

`GENERATED ... AS IDENTITY` is the current SQL-standard way to declare a
sequence-backed identity column. `SERIAL` remains supported; do not describe it
as forbidden. Identity generation alone does not enforce uniqueness, so use a
primary key or unique constraint when the values must be unique. Select key
type and generation behavior based on requirements, then keep the key name
consistent. PostgreSQL creates an index for a primary key or unique constraint,
but it does **not** automatically index the referencing side of a foreign key.
Consider an index on foreign-key columns when query and delete/update workloads
benefit from it; do not add one blindly.

## Constraints and indexes

PostgreSQL generates names when a constraint or index is unnamed. Common
engine-generated suffixes include `_pkey`, `_fkey`, `_key`, `_check`, `_excl`,
`_idx`, and `_seq`; treat these as implementation conventions, not a naming
API to build dependencies on. Generated names are subject to identifier
truncation. Explicit names make migrations and error messages easier to
understand.

PostgreSQL 18 and later also record `NOT NULL` constraints in `pg_constraint`
(for example `products_name_not_null`). Leave these generated names alone, and
expect them in catalog-based naming checks and schema diffs.

This guide recommends a type prefix because it keeps the object's purpose near
the beginning of a long name. PostgreSQL allows ordinary constraint names to
repeat on different tables, but primary-key, unique, and exclusion constraints
have backing indexes, whose names must be unique among relations in a schema.
Including table and column context avoids those collisions and makes catalog
entries easier to identify. Keep the full name to at most 63 bytes:

| Object | Recommended pattern | Example |
| --- | --- | --- |
| Primary key | `pk_<table>` | `pk_order_items` |
| Foreign key | `fk_<table>_<column>` | `fk_orders_billing_address_id` |
| Unique constraint | `uq_<table>_<columns>` | `uq_customers_email` |
| Check constraint | `chk_<table>_<purpose>` | `chk_orders_status_valid` |
| Exclusion constraint | `excl_<table>_<purpose>` | `excl_bookings_room_time` |
| Index | `idx_<table>_<columns>` | `idx_orders_customer_id` |
| Sequence | `<table>_<column>_seq` | `orders_id_seq` |

Name the referencing column(s) in a foreign key, not the parent table. Two
foreign keys from one table to the same parent (`billing_address_id` and
`shipping_address_id`) would otherwise get the same name, and the second fails.

PostgreSQL's native suffix style is also valid. Choose one approach for a
project rather than mixing prefix and suffix patterns. Constraint names should
identify the table and rule; index names should identify the table and indexed
columns. Use shorter stable names instead of relying on PostgreSQL to truncate
long names, since truncation can remove the distinguishing suffix.

Renaming a table does not rename its indexes, constraints, or owned sequences:
after `ALTER TABLE orders RENAME TO purchases`, `orders_pkey` and
`orders_id_seq` remain. Rename each explicitly. Renaming a primary-key, unique,
or exclusion constraint also renames its index.

## Types and data semantics

- Use `timestamptz` (`timestamp with time zone`) for a point in time that must
  be interpreted across time zones. PostgreSQL stores timezone-aware values in
  UTC and displays them in the session time zone; it does not retain the
  original timezone label. Use `date` for a calendar date without a time.
- Do not assume that a column named `timestamp` stores a timezone-aware
  instant: `timestamp` alone means `timestamp without time zone`.
- Use `numeric`/`decimal` where exact decimal arithmetic is required, such as
  financial amounts. Choose precision and scale from domain requirements.
  Floating-point types are approximate, and `money` can depend on locale
  settings; neither is a universal replacement for a deliberate numeric type.
- Name arrays for the plural values they contain (`tag_ids`). Use descriptive
  singular names for JSON objects (`shipping_address`, `metadata`). Apply one
  casing convention to JSON keys too; unlike SQL identifiers, JSON keys are
  case-sensitive.
- For a finite status set, choose a consistent value spelling and casing and
  enforce it with a constraint or an enum as appropriate. `text` plus a
  `CHECK` constraint and a PostgreSQL enum are both valid choices; the right
  trade-off depends on how the set is managed and changed. Names do not enforce
  the values' case or validity.

## Partitions, temporary tables, and query-local names

- **Partitions:** Partition child tables are relations with ordinary
  identifier limits. If names encode a time period or ordinal, leave room for
  the suffix in the parent name, for example `events_y2026m12` or
  `events_p03`. Prefer the partitioning tool's stable generated naming where
  applicable.
- **Temporary tables:** A `tmp_` prefix is a useful local convention for
  temporary or staging relations, but temporary tables are session-scoped and
  are not the same as unlogged tables.
- **Unlogged tables:** Use a purpose-based name. Unlogged describes durability
  behavior, not temporary lifetime; PostgreSQL truncates their data after a
  crash or unclean shutdown.
- **CTEs:** Name each `WITH` result after its logical contents
  (`eligible_customers`, `monthly_rollups`) rather than `cte1` or `step2`.

## Functions, procedures, triggers, and PL/pgSQL variables

- Name routines after their action and subject, such as `calculate_tax` or
  `purge_expired_sessions`. Prefixes such as `fn_` for functions and `sp_` for
  procedures are optional local conventions; PostgreSQL does not require them.
- Triggers for the same event on the same relation fire in alphabetical order
  by trigger name. Prefer independent trigger behavior. If execution order is
  deliberately relied upon, make it explicit with a zero-padded prefix such as
  `trg_01_orders_set_updated_at`, and document the dependency.
- PL/pgSQL can find a name ambiguous between a variable and a table column; by
  default this is an error. Qualify column references and choose clear
  parameter/local-variable conventions. Prefixes like `p_` for parameters and
  `v_` for local variables can help, but are not required when qualification
  and naming already make references unambiguous.

## Roles and replication objects

PostgreSQL roles are cluster-wide and can represent login users or group-like
privilege roles. One optional convention is `<app>_<environment>_<purpose>`
for service login roles (`orders_prod_writer`) and `role_<domain>_<purpose>`
for non-login privilege groups (`role_billing_reader`). Keep permission
assignment separate from the name and grant only the required privileges.

Replication slot names have a stricter character rule than ordinary SQL
identifiers: they may contain lowercase letters, digits, and underscores only.
Use a pattern such as `slot_<consumer>_<environment>` (`slot_warehouse_prod`).
Publications and subscriptions follow SQL identifier rules; patterns such as
`pub_<domain>` and `sub_<source>_<target>` are recommendations. A subscription
name must be distinct from other subscription names in the current database.

By default the subscription name is also used as the slot name on the
publisher. Keep it to `[a-z0-9_]` and unique across all subscribers of that
publisher cluster (include the consumer and environment), or set `slot_name`
explicitly; without it, a `sub_...` subscription creates a `sub_...` slot, not
`slot_...`. The slot name `pg_conflict_detection` is reserved.

## Quick review checklist

- Is the name at most 63 bytes, including any prefix, suffix, or partition tag?
- Will PostgreSQL fold it to lowercase as intended, without needing quotes?
- Does it avoid reserved keywords, system-column names, and the `pg_` prefix?
- Is the naming convention used consistently for sibling objects?
- Are constraint/index names explicit enough to diagnose, but short enough not
  to truncate?
- Are schema qualification and object scope clear?
- Are implementation conventions clearly distinguished from PostgreSQL rules?

## Official references

- [Lexical Structure](https://www.postgresql.org/docs/current/sql-syntax-lexical.html) — identifier characters, byte limit, truncation, case folding, and quoting.
- [PostgreSQL Limits](https://www.postgresql.org/docs/current/limits.html) and [Key Words](https://www.postgresql.org/docs/current/sql-keywords-appendix.html) — identifier length and keyword reference.
- [Schemas](https://www.postgresql.org/docs/current/ddl-schemas.html) and [CREATE SCHEMA](https://www.postgresql.org/docs/current/sql-createschema.html) — schema scope, `pg_` restrictions, and search path.
- [System Columns](https://www.postgresql.org/docs/current/ddl-system-columns.html) — names reserved for table system columns.
- [Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) — generated constraint names and foreign-key index behavior.
- [CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html) — relation-name namespace, constraint name scope, and temporary/unlogged behavior.
- [ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html) — renaming tables and constraints.
- [CREATE TYPE](https://www.postgresql.org/docs/current/sql-createtype.html) — type names share a schema namespace with tables.
- [CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html) — `IF NOT EXISTS` compares names only.
- [System Information Functions](https://www.postgresql.org/docs/current/functions-info.html) — `user` is equivalent to `current_user`.
- [PostgreSQL 18 Release Notes](https://www.postgresql.org/docs/current/release-18.html) — named `NOT NULL` constraints in `pg_constraint`.
- [Identity Columns](https://www.postgresql.org/docs/current/ddl-identity-columns.html) — identity columns backed by implicit sequences.
- [Date/Time Types](https://www.postgresql.org/docs/current/datatype-datetime.html) — `date`, `timestamp`, and `timestamptz` behavior.
- [Numeric Types](https://www.postgresql.org/docs/current/datatype-numeric.html) — exact numeric, approximate floating-point, and `money` types.
- [Monetary Types](https://www.postgresql.org/docs/current/datatype-money.html) — locale-sensitive `money` behavior.
- [JSON Types](https://www.postgresql.org/docs/current/datatype-json.html) — JSON/JSONB data behavior.
- [CREATE VIEW](https://www.postgresql.org/docs/current/sql-createview.html) — relation-name collisions within a schema.
- [Table Partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html) — partitioned table behavior and limitations.
- [Trigger Behavior](https://www.postgresql.org/docs/current/trigger-definition.html) — alphabetical trigger firing order.
- [PL/pgSQL Under the Hood](https://www.postgresql.org/docs/current/plpgsql-implementation.html) — variable/column name ambiguity.
- [CREATE ROLE](https://www.postgresql.org/docs/current/sql-createrole.html) — roles are cluster-wide and unify users and roles.
- [Replication Slots](https://www.postgresql.org/docs/current/warm-standby.html) and [CREATE SUBSCRIPTION](https://www.postgresql.org/docs/current/sql-createsubscription.html) — slot and subscription naming constraints.

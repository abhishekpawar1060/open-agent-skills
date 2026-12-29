# MySQL naming conventions

Use this reference for MySQL databases, tables, columns, indexes, constraints,
views, routines, triggers, events, partitions, and aliases. MySQL specifies
identifier syntax, limits, case behavior, and some object scopes; it does not
define a universal application naming style. Treat the patterns below as
recommendations and follow an existing project convention when it is consistent
and practical. Checked against MySQL 8.4 LTS and the 9.7 LTS keyword list
(later releases are numbered YY.M, such as 26.7); check the matching manual for
the server version and storage engine in use.

## Recommended baseline

- Use lowercase ASCII `snake_case` for identifiers: `order_items`,
  `created_at`, `fk_order_items_order_id`.
- Use descriptive nouns for data objects and action plus subject for routines,
  such as `calculate_tax` or `archive_expired_sessions`.
- Use one style consistently across databases, SQL migrations, application
  models, reporting tools, and generated queries.
- Prefer names that remain meaningful in logs and schema inspection. Avoid
  opaque abbreviations, unnecessary type prefixes, spaces, punctuation, and
  names that require quoting.
- Avoid reserved words even where quoting would make them legal. Reserved-word
  lists can change between MySQL releases; check the manual for the target
  version or query `INFORMATION_SCHEMA.KEYWORDS` on the server. 8.4 added
  `QUALIFY` and `TABLESAMPLE`; 9.7 added `EXTERNAL` and `LIBRARY`. Check against
  the version you will upgrade to: an unquoted table named `library` works on
  8.4 and fails on 9.7.
- Do not encode mutable details such as an owner, server, deployment date, or
  implementation choice unless that detail is part of the object's stable
  identity.

These are team conventions, not MySQL requirements. MySQL accepts many names
and styles that this guide discourages for portability and readability.

## Identifier rules and portability

- In MySQL 8.4, database, table, column, index, constraint, stored program,
  view, tablespace, server, log file group, and resource group identifiers can
  be up to 64 characters. Column aliases can be up to 256 characters in most
  contexts, but aliases used as columns in `CREATE VIEW` are limited to 64.
  User-defined variables are limited to 64 characters and compound statement
  labels to 16. Leave room below these limits for generated suffixes and future
  changes.
- MySQL stores identifiers in UTF-8 and measures these limits in characters.
  Identifiers can contain BMP Unicode characters, but supplementary Unicode
  characters and ASCII NUL are not permitted. Database, table, and column
  names cannot end in spaces. For portability across client libraries,
  operating systems, migration tools, and other databases, prefer ASCII
  letters, digits, and underscores.
- Unquoted identifiers may start with a digit but cannot consist only of
  digits. Use a letter or underscore first to avoid confusion with numbers and
  improve compatibility.
- Identifiers containing special characters or reserved words must be quoted
  when referenced. MySQL's normal identifier quote is the backtick (`` ` ``);
  double quotes are identifier quotes only when `ANSI_QUOTES` SQL mode is on.
  Avoid names that need quoting rather than depending on a SQL mode.
- Avoid the dollar sign as the first character of an unquoted database, table,
  view, column, stored program, or alias name; MySQL deprecates this usage.
- Database and table name case behavior depends on the operating system and
  `lower_case_table_names`. That setting is established when the server is
  initialized and affects storage and comparisons. Column, index, partition,
  event, resource-group, and stored-routine names are case-insensitive on all
  platforms. Trigger names follow the underlying file system's case behavior;
  `lower_case_table_names` does not control trigger-name case. Table aliases
  can be case-sensitive on Unix. `CHECK` constraint names are case-sensitive.
  Use lowercase names consistently, never rely on case alone to distinguish
  objects, and keep `lower_case_table_names` consistent across environments.
- A MySQL schema is a database: `CREATE SCHEMA` is a synonym for
  `CREATE DATABASE`. Do not plan separate nested schema namespaces as in
  PostgreSQL. A database is the main namespace boundary for its objects.

The hard limits and quoting/case behavior are described in the MySQL manual's
[schema object names](https://dev.mysql.com/doc/refman/8.4/en/identifiers.html),
[identifier length limits](https://dev.mysql.com/doc/refman/8.4/en/identifier-length.html),
and [identifier case sensitivity](https://dev.mysql.com/doc/refman/8.4/en/identifier-case-sensitivity.html)
sections.

## Databases, tables, and views

| Object | MySQL scope or rule | Recommended pattern | Example |
| --- | --- | --- | --- |
| Database (schema) | Database namespace; 64 characters maximum. | `<application>_<domain>`; put environment in the name only when databases for multiple environments share a server. | `commerce`, `commerce_reporting` |
| Table | Shares a database namespace with views; 64 characters maximum. | Plural domain noun; use a clear domain term for join tables. | `customers`, `order_items`, `enrollments` |
| View | Shares its database namespace with base tables; 64 characters maximum. | Domain noun describing the exposed result. Add `vw_` only if the team consistently marks object types. | `active_customers`, `vw_active_customers` |
| Temporary table | Session-specific temporary object; table name still follows identifier rules. | `tmp_<purpose>` to distinguish it from permanent tables. | `tmp_import_rows` |
| Partition | Partition names are identifiers, with limits and rules depending on partitioning syntax. | `<table>_<period>` or `<table>_p<ordinal>`; reserve space for the suffix. | `events_2026_12`, `events_p003` |

Use consistent singular or plural table names; MySQL does not require either.
Plural nouns are a practical default when tables represent sets of entities.
Name a many-to-many table after its domain concept when possible (`enrollments`)
or combine the component names in a stable order (`users_roles`). Avoid
redundant names such as `customer_table`.

Keep environment naming at the deployment boundary unless a shared server
actually hosts several environments. If included, use one stable order such as
`<application>_<environment>` (`billing_prod`) and do not vary the order across
databases.

Do not use MySQL's system schemas (`mysql`, `information_schema`,
`performance_schema`, or `sys`) for application data or as application database
names.

A temporary table can have the same name as a permanent table in the same
database. Within its session, the temporary table hides the permanent table
until the temporary table is dropped or the session ends. Prefer the `tmp_`
prefix to make temporary tables distinguishable and reduce accidental shadowing.

## Columns and data fields

| Column purpose | Recommended pattern | Example |
| --- | --- | --- |
| Primary key | `id` for a single-column surrogate key; use a domain key when that is the actual stable identifier. | `id`, `invoice_number` |
| Foreign key | `<referenced_entity_singular>_id`, or `<role>_<entity>_id` | `customer_id`, `billing_address_id` |
| Boolean | Predicate beginning with `is_`, `has_`, or `can_` | `is_active`, `has_verified_email` |
| Timestamp / instant | `<event>_at` | `created_at`, `expires_at` |
| Date without time | `<event>_date` or a clear noun | `birth_date`, `due_date` |
| Count | `<subject>_count` | `item_count` |
| Amount or aggregate | State the unit or meaning where needed | `total_amount`, `tax_amount`, `duration_seconds` |
| Status / category | `<entity>_status` or a contextually clear noun | `order_status`, `status` |

Name columns for their meaning, not their SQL type (`price`, not `decimal_value`).
Use the same spelling for the same concept in every table. A foreign-key column
needs a type compatible with the referenced key. Name it
`<referenced_entity_singular>_id`, or `<role>_<entity>_id` when several columns
reference the same table (`billing_address_id`, `shipping_address_id`). If the
referenced key is a domain key such as `invoice_number`, reuse that name.
For composite keys, keep the component order consistent in declarations,
constraints, and indexes.

Do not use generic names such as `data`, `value`, or `type` when a domain term
is available. `rank` is reserved and fails unquoted; `value` is nonreserved and
legal, but vague. Avoid
embedding units ambiguously: use names such as `amount_cents`,
`distance_meters`, or `duration_seconds` when unit clarity matters.

## Primary keys, constraints, and indexes

MySQL can generate names for unnamed constraints and indexes. Generated names
are convenient for prototypes but can be harder to reference in migrations,
diagnostics, and operations. Explicitly name important constraints and
secondary indexes using short, predictable names. MySQL's `PRIMARY KEY` index
is always named `PRIMARY`; it cannot be given another index name. InnoDB
requires an index for foreign-key columns and may create one automatically if
none exists, so decide explicitly whether a suitable existing index serves the
query and relationship needs.

Recommended patterns:

| Object | Recommended pattern | Example |
| --- | --- | --- |
| Primary key | MySQL fixed name `PRIMARY`; no custom name | `PRIMARY` |
| Foreign-key constraint | `fk_<table>_<column>` | `fk_order_items_order_id` |
| Unique index | `uq_<table>_<columns>` | `uq_customers_email` |
| Check constraint | `chk_<table>_<purpose>` | `chk_orders_total_nonnegative` |
| Nonunique index | `idx_<table>_<columns>` | `idx_orders_customer_id_created_at` |
| Full-text index | `ft_<table>_<columns>` | `ft_articles_title_body` |
| Spatial index | `spx_<table>_<column>` (`sp_` reads as stored procedure) | `spx_locations_position` |

MySQL-specific namespace details matter when selecting a pattern:

- Index names need to be unique within their table, not across the whole
  database. Including the table name is still useful when index names appear in
  logs or monitoring. A unique index enforces uniqueness; its index name is
  distinct from a foreign-key or `CHECK` constraint symbol.
- Foreign-key and `CHECK` constraint names must each be unique in the whole
  database, not just in their table. A `chk_total_nonnegative` on `orders`
  blocks the same name on `invoices`; PostgreSQL allows it, so ported DDL can
  fail here. Always include the child table in the name.
- Name the referencing column(s) in a foreign key, not the parent table. Two
  foreign keys from one table to the same parent (`billing_address_id`,
  `shipping_address_id`) would otherwise get the same name, and the second fails.
- Do not reuse one name across constraint types. A unique key and a foreign key
  with the same name on one table fail. Where MySQL does accept a shared
  name, use distinct prefixes (`fk_`, `uq_`, `chk_`) anyway: when different constraint types share a name,
  generic `ALTER TABLE ... DROP CONSTRAINT` and `ADD CONSTRAINT` operations
  can be ambiguous and fail; use type-specific syntax when working with an
  existing schema that has such collisions.
- Constraint names and index names have a 64-character limit. Keep names short;
  abbreviate only established terms and preserve the distinguishing table and
  column/purpose components. An unnamed foreign key is called `<table>_ibfk_<n>`, so on a
  table name over 57 characters it fails with an identifier-too-long error.
  Name the constraint explicitly or shorten the table name.
- A foreign key includes both a constraint name and an associated index name
  conceptually. The `CONSTRAINT` symbol is the name used to identify the
  constraint; do not assume an `index_name` in the foreign-key syntax names the
  constraint when no symbol is supplied.

For a composite index, list columns in index order in the name. For a unique
index, use `uq_` to communicate uniqueness. Do not add an index merely to have
a matching name: index design should reflect query patterns, foreign-key
requirements, and write/storage costs.

MySQL documents index and primary-key naming in [`CREATE TABLE`](https://dev.mysql.com/doc/refman/8.4/en/create-table.html), foreign-key naming and scope in [FOREIGN KEY constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html), and `CHECK` constraint names in [CHECK constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html).

## Renaming tables

`RENAME TABLE` does not carry everything with it:

- Privileges granted on the old table or view name do not move. Grant them again.
- Foreign keys named `<old_table>_ibfk_*` are renamed; other names, such as
  `fk_<old_table>_<column>`, keep the old table name. Recreate them if the name
  must match.

## Routines, triggers, and events

| Object | Recommended pattern | Example |
| --- | --- | --- |
| Procedure | Verb plus subject | `rebuild_daily_summary` |
| Function | Verb or computed concept | `calculate_tax`, `normalize_phone_number` |
| Trigger | `trg_<table>_<timing>_<event>_<purpose>` | `trg_orders_before_update_set_updated_at` |
| Event | `evt_<purpose>_<frequency-or-scope>` | `evt_cleanup_expired_sessions_daily` |
| Input parameter | `p_<meaning>` | `p_customer_id` |
| Output parameter | `out_<meaning>` | `out_total_amount` |
| Input/output parameter | `io_<meaning>` | `io_retry_count` |
| Local variable | `v_<meaning>` | `v_total_amount` |

Stored procedures and stored functions can have the same name in a database,
but give them distinct names when that would help readers and tools distinguish
their invocation. Stored functions share a namespace with loadable functions;
avoid colliding with built-in or loadable function names because parsing and
name resolution can become confusing. Keep routines descriptive and use
parameter/local variable names that are distinct from column names, or qualify
column references, to reduce ambiguity inside stored programs. Prefixes such as
`sp_` and `fn_` for routines and `p_`, `out_`, `io_`, and `v_` for parameters
and local variables are optional conventions. Use them consistently only when
they fit the project's existing style. Avoid local variable names that collide
with column names: MySQL can resolve an unqualified column reference as a local
variable instead. Qualify columns with their table or table alias when needed.
See [Local Variable Scope and Resolution](https://dev.mysql.com/doc/refman/8.4/en/local-variable-scope.html).

Trigger names share a schema (database) namespace: every trigger in one
database must have a unique name, even when triggers are attached to different
tables. Include the table name in each trigger name to avoid collisions.

Use trigger names to expose the table, timing, event, and purpose. MySQL fires
multiple triggers for the same table, timing, and event in creation order unless
`PRECEDES` or `FOLLOWS` changes that order. Do not rely on alphabetic trigger
ordering; if order is required, declare and document it explicitly. Trigger
names are limited to 64 characters.

Name scheduled events after their work, adding cadence only where it helps
operations. Do not encode exact schedules that can change; configure timing in
the event definition. Use separate event names for separate responsibilities.

## Aliases, CTEs, and query-local names

- Use short, meaningful aliases in joins (`cust`, `ord`, or consistent `c`,
  `o`). Never use the singular of `orders` or `groups` as an alias: `order` and
  `group` are reserved, so `FROM orders AS order` is a syntax error. Qualify
  columns when more than one source contains the same name.
- Name Common Table Expressions (CTEs) for the rows or transformation they
  represent, such as `eligible_customers` or `monthly_totals`, rather than
  `cte1` or `step2`.
- Give expression columns explicit aliases in reports and views. Alias names in
  a view's column list must be unique, and view output column names are limited
  to 64 characters.
- Avoid aliases that collide with column names when MySQL's resolution rules
  could make `ORDER BY`, `GROUP BY`, or `HAVING` ambiguous.

## Accounts and roles

MySQL account names (`'user_name'@'host_name'`) are string values with account
matching rules, not ordinary schema identifiers. User names are limited to 32
characters. Keep each account's purpose clear and stable, for example
`billing_prod_writer`, and use the host component to express the permitted
connection origin. Roles have similar `'role_name'@'host_name'` syntax; choose
names by application or domain plus access purpose, such as
`billing_read_only` or `billing_migration_admin`. Keep the user part within the
32-character limit. Grant only required privileges; a descriptive name does
not itself enforce access. Do not put passwords, tokens, or other secrets in
account names.

## Other MySQL identifiers

- **Generated columns:** name the column after the value's business meaning,
  just like a stored column (`normalized_email`), rather than its generation
  mechanism.
- **Prepared statements, cursors, conditions, and savepoints:** use concise,
  purpose-based names local to the statement or stored program, such as
  `stmt_find_customer`, `cur_pending_orders`, or `savepoint_before_update`.
- **Compound-statement labels:** use a short purpose-based label such as
  `retry_loop`; labels have a 16-character limit.
- **User-defined variables:** use a recognizable prefix and purpose, such as
  `@reporting_row_count`; variables have a 64-character limit and are
  session-scoped. Avoid treating them as durable application state.
- **Tablespaces, servers, resource groups, and logfile groups:** these are
  administrative identifiers with a 64-character maximum. Use a stable
  resource or purpose name rather than an ephemeral host or deployment detail.
  Logfile-group names are case-sensitive on every platform, so do not vary
  their casing.
- **Sequences:** MySQL does not provide a general-purpose SQL sequence object
  like PostgreSQL. For generated integer keys, name the table column by its
  domain role (commonly `id`) and use `AUTO_INCREMENT` where appropriate.

## Reserved words and validation

MySQL permits many nonreserved keywords as identifiers, while reserved words
usually need quoting. The reserved list changes between releases, and even
nonreserved built-in function names can have parsing caveats. Check a proposed
name against the [keywords and reserved words list](https://dev.mysql.com/doc/refman/8.4/en/keywords.html)
for the target server version. On a running server, inspect
`INFORMATION_SCHEMA.KEYWORDS` (including its `RESERVED` flag) for that server's
keyword set. Prefer renaming a collision over adding permanent backticks to
application SQL.

Before adopting a convention in an existing database, inspect its actual
identifiers, `lower_case_table_names` setting, SQL mode, MySQL version, and
storage engine. Treat behavior documented for InnoDB separately from behavior
for other engines. Identifier syntax and limits are not the same as a naming
style: passing a DDL statement only proves the server accepts that identifier.

## Official references

- [MySQL 8.4 Reference Manual: Schema Object Names](https://dev.mysql.com/doc/refman/8.4/en/identifiers.html)
- [Identifier Length Limits](https://dev.mysql.com/doc/refman/8.4/en/identifier-length.html)
- [Identifier Case Sensitivity](https://dev.mysql.com/doc/refman/8.4/en/identifier-case-sensitivity.html)
- [Keywords and Reserved Words](https://dev.mysql.com/doc/refman/8.4/en/keywords.html) and the [MySQL 9.7 list](https://docs.oracle.com/cd/E17952_01/mysql-9.7-en/keywords.html)
- [The INFORMATION_SCHEMA KEYWORDS Table](https://dev.mysql.com/doc/refman/8.4/en/information-schema-keywords-table.html)
- [CREATE TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/create-table.html)
- [CREATE TEMPORARY TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/create-temporary-table.html)
- [ALTER TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html)
- [RENAME TABLE Statement](https://dev.mysql.com/doc/refman/8.4/en/rename-table.html)
- [MySQL System Schema](https://dev.mysql.com/doc/refman/8.4/en/system-schema.html)
- [FOREIGN KEY Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html)
- [CHECK Constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html)
- [CREATE TRIGGER Statement](https://dev.mysql.com/doc/refman/8.4/en/create-trigger.html)
- [Trigger Syntax and Examples](https://dev.mysql.com/doc/refman/8.4/en/trigger-syntax.html)
- [CREATE EVENT Statement](https://dev.mysql.com/doc/refman/8.4/en/create-event.html)
- [CREATE PROCEDURE and CREATE FUNCTION Statements](https://dev.mysql.com/doc/refman/8.4/en/create-procedure.html)
- [Grant Tables](https://dev.mysql.com/doc/refman/8.4/en/grant-tables.html)
- [Specifying Account Names](https://dev.mysql.com/doc/refman/8.4/en/account-names.html)
- [Specifying Role Names](https://dev.mysql.com/doc/refman/8.4/en/role-names.html)
- [Stored Program Restrictions](https://dev.mysql.com/doc/refman/8.4/en/stored-program-restrictions.html)
- [User Names and Passwords](https://dev.mysql.com/doc/refman/8.4/en/user-names.html)

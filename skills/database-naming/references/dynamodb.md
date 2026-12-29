# DynamoDB naming conventions

Use this reference for Amazon DynamoDB tables, attributes, primary keys,
secondary indexes, and expression aliases. AWS defines name syntax and limits,
but most application naming styles are conventions. Follow the existing data
model and application style where it is consistent. This guide is based on the
current AWS DynamoDB Developer Guide; verify limits against the AWS docs linked
below when working with a specific SDK or infrastructure-as-code tool.

## Start with access patterns

DynamoDB is schemaless apart from the primary key and index key definitions.
Unlike a relational database, you do not declare every item attribute when you
create a table. Name a table for the collection or bounded context it serves,
then choose key and index names to support the queries the application needs.
Naming alone does not make an access pattern efficient: partition key values
must also distribute requests well, and sort key values should support the
required ordering and range queries.

AWS does not mandate a casing convention. All names are UTF-8 and case-sensitive,
so choose one style and preserve it exactly in application code, expressions,
streams, ETL jobs, and infrastructure definitions. For a language-neutral
project, lowercase `snake_case` is a readable default. Match an established
application convention such as `camelCase` when that reduces translation and
case errors. These are recommendations, not DynamoDB requirements.

## Hard naming rules

| Name | AWS rule | Practical recommendation |
| --- | --- | --- |
| Table | 3–255 characters; only ASCII letters, digits, `_`, `-`, and `.`. Unique within an AWS account and Region. | Use a stable application/domain name and add an environment suffix only when needed to distinguish deployments. |
| Secondary index | 3–255 characters; same allowed characters as table names; unique within its table. | Name for the access pattern or query purpose, not just its creation order. |
| Attribute | Normally 1 character to less than 64 KB in UTF-8 size. Attribute names count toward item size and metering. | Keep names concise but meaningful; use a consistent casing and vocabulary. |
| Primary or secondary index key attribute | 1 character to at most 255 bytes in UTF-8 (255 ASCII characters). | Keep partition and sort key names short and stable. |
| Projected attribute name | For user-specified projected attributes on a local secondary index, at most 255 bytes in UTF-8 (255 ASCII characters). | Prefer concise attribute names, especially for projections. |

Names are case-sensitive: `Orders`, `orders`, and `ORDERS` are different names.
Table/index names cannot use spaces, `#`, `:`, slashes, or other punctuation
outside the allowed character set. Attribute names are more permissive, but
reserved words and the special expression characters `#` and `:` can require
expression aliases. Avoid those names for new attributes when a clear
alternative is available.

Tables are unique per AWS account and Region, so a table name does not need to
encode the account or Region. If several environments share one account and
Region, include the environment in a consistent position, for example
`orders_dev` and `orders_prod`. If environments use separate accounts or
Regions, environment text in the table name is optional; choose based on the
operational value and retain the 255-character maximum. Do not put a Region in
the table name: every replica of a global table has the same name.

In CloudFormation or CDK, omit `TableName` and pass the generated name through
configuration unless something outside the stack needs a fixed name. With an
explicit name, any update that needs replacement, such as a key schema change,
fails until the name is changed.

## Tables and indexes

| Object | Recommended pattern | Example |
| --- | --- | --- |
| Table | `<application>_<domain>` or a concise domain noun | `commerce_orders`, `sessions` |
| Global secondary index (GSI) | `gsi_<access_pattern>` | `gsi_customer_created_at` |
| Local secondary index (LSI) | `lsi_<alternate_sort_order>` | `lsi_order_status` |

Use one consistent index pattern within a table. Prefixes such as `gsi_` and
`lsi_` make an index's type apparent in logs and infrastructure definitions;
they are local conventions. Avoid generic names such as `index1` or names that
only describe an implementation detail. If a single-table model intentionally
overloads indexes for multiple entity types, name the index for the shared
access pattern and document which item types populate it.

Tables and indexes are separate named resources. Index names need only be
unique within the table, so the table name is not required inside each index
name. Indexes are costly schema choices: create one for a defined access
pattern, and keep its key attributes and projection aligned with that pattern.

## Primary keys and key attributes

DynamoDB primary keys contain a partition key and optionally a sort key. Key
attribute names and their types are declared when the table or index is created;
other attributes can vary by item. Key attribute values must be scalar String,
Number, or Binary values. Choose key names and key-value formats deliberately,
because changing a key design later requires data and application migration.
String and Binary partition-key values have a maximum length of 2,048 bytes;
String and Binary sort-key values have a maximum length of 1,024 bytes. These
limits apply to key values, not attribute names. String and Binary key values
cannot be empty.

### Multi-table model

When each table represents one entity type, use domain-specific key names that
are easy to understand in code and diagnostics:

| Key role | Example attribute | Example value |
| --- | --- | --- |
| Entity identifier / partition key | `customer_id` | `customer-4821` |
| Alternate ordering / sort key | `created_at` | `2026-12-19T08:30:00Z` |

The attribute name should describe the key's meaning, and the value should use
a stable, documented representation. Keep key attributes consistently named
across tables when they represent the same concept (`customer_id` everywhere).
If multiple items can share the same partition key and timestamp, add a stable
unique tie-breaker to the sort key value (for example,
`2026-12-19T08:30:00Z#order-913`) so distinct items do not collide.

### Single-table model

For a single-table design with multiple entity types, generic key attribute
names such as `pk` and `sk` (or `PK` and `SK`) are a common convention. Pick
one exact spelling and casing. Use explicit entity/type discriminators and a
consistent delimiter in composite key values so item types and query ranges
remain unambiguous. For example:

```text
pk = CUSTOMER#customer-4821
sk = PROFILE

pk = CUSTOMER#customer-4821
sk = ORDER#2026-12-19T08:30:00Z#order-913
```

For a new GSI, first consider multi-attribute keys: up to 4 partition and 4 sort
attributes, using natural names such as `tournament_id` + `region`. Queries must
give equality on all partition attributes and use sort attributes left to right
without skipping. This applies to GSIs only; base tables and LSIs keep
single-attribute keys. Use synthetic `gsi1_pk`/`gsi1_sk` when the index is
overloaded across entity types or the tooling does not support multi-attribute
keys.

For synthetic index key attributes, a numbered convention such as `gsi1_pk`,
`gsi1_sk`, `gsi2_pk`, and `gsi2_sk` can be compact and easy to map to index
definitions. In a single-table design, document each index's entity types,
partition values, sort values, and supported query patterns. Do not assume that
the number alone explains an index's meaning.

These patterns are architectural choices rather than AWS standards. Do not
mix a generic single-table key scheme and entity-specific key names without a
deliberate model; choose what makes the actual access patterns maintainable.

### Key value format guidance

- Use a consistent delimiter and escaping rule for composite values, such as
  `ENTITY#identifier`; make sure delimiters cannot make component boundaries
  ambiguous.
- Keep entity/type prefixes and casing stable (`ORDER#`, not a mixture of
  `Order#` and `order#`). DynamoDB string comparisons are case-sensitive and
  ordered by UTF-8 bytes.
- Encode sortable values in a canonical format. ISO 8601 UTC timestamps are
  lexically sortable when represented consistently; numeric sort keys should
  remain numeric rather than being converted to arbitrary strings.
- Avoid low-cardinality or heavily skewed partition key values, such as a
  single status or current date, when they would concentrate traffic. Choose
  partition key values with enough distribution for the workload.
- Add a shard/bucket suffix only when the workload requires write sharding;
  sharding changes read and write patterns and should be designed explicitly.

AWS recommends partition key designs that distribute activity across many
distinct values. The key value pattern is part of the data model, not just a
cosmetic name choice.

## Item attributes and document fields

Attribute names should communicate their meaning without repeating the table
name or stored type. Keep a vocabulary consistent across item types and nested
maps. Suggested patterns:

| Attribute purpose | Recommended pattern | Example |
| --- | --- | --- |
| Boolean | Predicate such as `is_`, `has_`, or `can_` | `is_active`, `has_verified_email` |
| Timestamp instant | `<event>_at` | `created_at`, `expires_at` |
| Date-only value | `<event>_date` | `birth_date`, `due_date` |
| Foreign/reference identifier | `<entity>_id` | `customer_id`, `parent_id` |
| Count | `<subject>_count` | `item_count` |
| Unit-bearing quantity | `<quantity>_<unit>` | `duration_seconds`, `amount_cents` |
| Discriminator | `entity_type` or `record_type` | `entity_type: "ORDER"` |

Avoid repeating the parent map's meaning in a nested attribute: for example,
prefer `address.city` over a nested field named `address_city`. Avoid names
that describe implementation instead of meaning (`string_value`). Keep
attribute names concise: DynamoDB includes the UTF-8 byte length of attribute
names in item size, and AWS notes that shorter names can reduce storage and
throughput consumption. Balance that benefit against readability, especially
for frequently accessed key attributes.

Attribute names can be nested in maps. Use consistent casing at every depth;
JSON and DynamoDB attribute names are case-sensitive. A logical field should
not be spelled differently across entity types unless the meanings differ.
An `<entity>_id` attribute is a naming convention only; DynamoDB does not
enforce relational foreign-key constraints. Validate references in the
application or through the data model where that relationship matters.

DynamoDB has no native date or time data type. Store instants consistently as
either Number values (commonly Unix epoch) or ISO 8601 String values, and make
the unit, timezone, and precision clear in schema documentation. Names such as
`created_at` describe meaning but do not specify or enforce the representation.

### TTL and timestamps

When using Time to Live (TTL), choose a name that makes the stored representation
clear, such as `expires_at_epoch_seconds`. DynamoDB TTL values must be Number
values containing Unix epoch time in seconds. `expires_at` is also reasonable
when the application's schema documentation clearly states the unit and type.
Use separate names for event timestamps and expiration timestamps; a name
alone does not make a value eligible for TTL processing. TTL deletion is
asynchronous and can occur after the expiration time, so do not use a TTL field
as an exact execution deadline. Values more than five years in the past, or in
any other format, are ignored rather than expired, so do not backfill with 0.
The bare name `ttl` is a reserved word in expressions.

## Expressions and reserved words

DynamoDB allows reserved words and characters in attribute names, but using
them in expressions can require placeholders. The expression attribute name
map binds a placeholder such as `#status` to the actual attribute name. The
`#` placeholder syntax is for expressions; it is not part of the stored
attribute name.

- Avoid DynamoDB reserved words as attribute names when a simple alternative
  exists. The list is case-insensitive, and the error appears only when an
  expression first uses the name. Common names on the list (checked 2026-12):
  status, name, type, date, timestamp, ttl, count, counter, role, state, region,
  owner, user, data, items, key, value, source, token, session, group, order,
  url, duration, location, level, year, hash. Not reserved: id, pk, sk, version,
  content, entity_type. Prefer qualified names (`order_status`, `expires_at`) or
  always alias with `#name`. Check the AWS list, or run
  `scripts/validate_name.py dynamodb-attribute`, for anything else.
- Avoid `#` and `:` in new attribute names where practical because they have
  special meaning in expression syntax. When such names must be used, use
  expression attribute name/value placeholders correctly.
- Use aliases for reserved words, names containing special characters, and
  ambiguous nested document paths. Attribute names that begin with a digit or
  contain spaces also require aliases in expressions. Names containing
  hyphens or dots require aliases; a dot is interpreted as a document-path
  separator, so alias a literal attribute name that contains a dot. Do not
  assume SQL-style quoting or backticks work in DynamoDB expressions.

## Renaming

Tables, indexes, and key attributes cannot be renamed in place. Create a new
table or GSI under the new name, write to both, backfill, move readers, then
delete the old one. An LSI can only be created with its table, so renaming one
means a new table.

## Validation checklist

Before adopting a name, check that:

1. Table and index names meet the 3–255-character rule and use only the
   permitted ASCII characters.
2. Names use the chosen case exactly; AWS treats them as case-sensitive.
3. The table name is unique in the target account and Region, and each index
   name is unique within its table.
4. Attribute names are concise, consistent, and below the applicable limit,
   especially for secondary-index keys and projected attributes.
5. Reserved words and expression special characters will not complicate
   expressions, or expression aliases are included in the implementation.
6. Key attribute names and key-value formats support the documented access
   patterns and distribute workload appropriately.
7. Environment, entity, and index naming conventions are consistent across
   CloudFormation/CDK/Terraform, application code, and operational tooling.

## Official references

- [Supported data types and naming rules](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.NamingRulesDataTypes.html)
- [Constraints in Amazon DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html)
- [KeySchemaElement API](https://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_KeySchemaElement.html)
- [Basic operations on DynamoDB tables](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/WorkingWithTables.Basics.html)
- [DynamoDB core components](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)
- [Expression attribute names](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ExpressionAttributeNames.html)
- [Reserved words in DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ReservedWords.html)
- [Designing partition keys to distribute your workload](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-uniform-load.html)
- [Partitions and data distribution](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.Partitions.html)
- [Time to Live (TTL)](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html) and [computing TTL values](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/time-to-live-ttl-before-you-start.html)
- [Multi-attribute GSI keys](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.DesignPattern.MultiAttributeKeys.html)
- [Global tables: how it works](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/V2globaltables_HowItWorks.html)
- [CloudFormation `AWS::DynamoDB::Table`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-dynamodb-table.html)
- [Projection API](https://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_Projection.html)

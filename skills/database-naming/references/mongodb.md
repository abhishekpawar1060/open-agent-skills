# MongoDB naming conventions

Use this reference for MongoDB database and collection names, document fields,
indexes, views, aggregation outputs, and MongoDB deployment labels. MongoDB sets
some hard limits, but most application naming styles are conventions. Follow the
project's established style; where none exists, use the recommendations below.

## Choose a consistent style

- Match field casing to the application ecosystem. For a JavaScript/TypeScript
  application, use `camelCase` (`customerId`, `createdAt`); for a Python
  application, `snake_case` (`customer_id`, `created_at`) is often more natural.
- Use the same spelling and casing for a concept wherever it appears, including
  nested documents, query code, validation rules, and indexes.
- Prefer clear names that describe meaning. Avoid opaque abbreviations, type
  prefixes, and names that collide with MongoDB operators or system concepts.
- Treat examples in this guide as recommendations, not MongoDB-enforced
  standards, unless identified as a rule or limit.

## Databases and collections

| Object | MongoDB rule or limit | Recommended pattern | Example |
| --- | --- | --- | --- |
| Database | Non-empty and fewer than 64 bytes. Names cannot contain a null byte. Character restrictions vary by operating system; see the limits reference. | Lowercase app and environment, separated by `_` or `-`; use one style consistently. Two databases whose names differ only by case are rejected. | `orders_prod` |
| Collection | Non-empty; cannot contain `$` or a null byte; cannot start with `system.` or contain `.system.`. The first character should be a letter or `_`. | Plural noun in the project's chosen casing. Avoid punctuation that requires special collection access APIs. | `customers`, `orderItems` |
| Full namespace | `<database>.<collection>` is limited to 255 bytes for unsharded collections and views; 235 bytes for sharded collections; on Atlas Free and Flex clusters, 95 bytes for the namespace and 38 bytes for the database name. | Keep each component concise enough that the full namespace remains within the limit. | `orders_prod.orderItems` |

MongoDB uses `admin`, `local`, and `config` as system databases. Do not use
those names for application databases. Database character rules are
platform-dependent: MongoDB documents stricter restrictions on Windows than on
Unix/Linux, so verify the limits for the deployment platform before relying on
special characters. In a new project, lowercase names avoid case ambiguity and
are easier to use consistently.

MongoDB permits collection names with some characters that are inconvenient in
shells and tools. Use ordinary letters, digits, and underscores for portable,
easy-to-query names. In `mongosh`, unusual names may require
`db.getCollection("name")` instead of property access.

ODMs may derive the collection name. Mongoose lowercases and pluralizes the
model name (`OrderItem` becomes `orderitems`, not `orderItems`), so queries
silently hit another, empty collection. When the collection name is chosen or
already exists, set it explicitly:
`new Schema({...}, { collection: "orderItems" })`.

## Fields and document shape

| Field purpose | Recommended pattern | Example |
| --- | --- | --- |
| Identifier | MongoDB's reserved `_id` field | `_id` |
| Boolean | `is`, `has`, `can`, or another clear predicate | `isActive`, `hasVerifiedEmail` |
| Exact point in time | `<event>At` (camelCase) or `<event>_at` (snake_case) | `createdAt` |
| Calendar date | `<event>Date` or `<event>_date` | `birthDate` |
| Count | `<subject>Count` | `itemCount` |
| Aggregate amount | `total<Subject>` or a domain-specific quantity | `totalAmount` |
| Status or enum | Singular concept name | `status`, `role` |

Field names must not contain a null byte and must be unique within each
document. `_id` is reserved for the document identifier; for standard
collections MongoDB requires it, creates a unique index for it, and does not
allow it to be changed. Its value can use most BSON types, but not an array,
regular expression, or `undefined`. Time-series collections are an exception:
MongoDB does not create an `_id` index for them.

Starting in MongoDB 5.0, the server can store field names containing `.` or
starting with `$`, but MongoDB advises against them. Such names cannot be
indexed, used in shard keys, validated with `$jsonSchema`, or used with
Client-Side Field Level Encryption, among other restrictions. They also require
special query/update operators and can cause import/export or Extended JSON
problems. Avoid them for application fields unless interoperating with an
external format requires them.

On collections with a self-managed `$text` index, `language` is a control field.
Unsupported values fail with `language override unsupported`; supported ones
silently change stemming. Name application data `locale` or
`programmingLanguage`, or set `language_override` to an unused field name when
creating the index.

Use BSON `Date` for instants and document the application's timezone handling.
For a date with no time-of-day meaning, choose a consistent representation and
document it; a UTC-midnight `Date` can shift calendar days when rendered in
another timezone. Do not use BSON `Timestamp` as an application event time; it
serves MongoDB's internal operation-time use cases. Use `Decimal128` when exact
decimal arithmetic is needed, such as monetary values, rather than relying on
binary floating point.

Keep enum values consistent in spelling and case, and enforce allowed values
with collection schema validation when appropriate. Naming alone does not
enforce a data type or an allowed value set.

## Embedded documents and references

Use a singular noun for one embedded object and a plural noun for an array when
that matches the data's meaning:

```javascript
{
  address: { street: "Main St", city: "Pune" },
  orderItems: [{ productId: "...", itemCount: 2 }]
}
```

These are naming conventions, not schema rules. Choose embedding or references
based on access patterns, growth, update behavior, and document size. When using
a manual reference, name it for the referenced entity and retain the target
identifier's BSON type, for example `customerId` or `customerIds`. MongoDB
generally recommends manual references over DBRefs unless an application has a
specific need for DBRefs. A manual reference does not automatically enforce a
foreign-key relationship.

## Indexes

MongoDB generates a default index name by joining indexed field names and index
directions with underscores, such as `customerId_1_createdAt_-1`. You can
provide a custom `name` when creating an index. Index names must be unique within
the collection and cannot be renamed after creation; changing one requires
dropping and recreating the index.

Use an explicit name when it makes operations and query-plan output easier to
understand. Include the important fields and, where useful, the index purpose:

| Index purpose | Example |
| --- | --- |
| Single-field index | `customerId_1` |
| Compound index | `orders_customerId_createdAt_idx` |
| Unique index | `customers_email_unique_idx` |
| TTL index | `sessions_expiresAt_ttl_idx` |

These are local naming patterns, not required MongoDB syntax. Keep a custom
index name stable and avoid encoding details that may change independently of
the indexed keys.

## Views and specialized collections

- **Views:** A standard view is read-only and cannot be renamed after creation.
  Give it a stable domain name. A `vw_` prefix or `View` suffix is optional;
  use one only if the project benefits from distinguishing views from
  collections by name.
- **Time-series collections:** Choose a collection name that describes the
  measurements, such as `sensorReadings`. The configured `timeField` must name
  a field whose values are BSON Dates. The optional `metaField` should identify
  stable metadata that rarely changes; use normal document field naming for
  both. MongoDB uses these fields when grouping and organizing time-series data.
- **Capped collections:** Name them for their data purpose, not merely because
  they are capped. Capped status is a storage behavior, not a naming rule.
- **Temporary or staging collections:** A `tmp_` prefix can make lifecycle
  intent visible, but it does not make cleanup safe. Use explicit lifecycle
  controls and avoid deleting collections based on a name prefix alone.

## Aggregation names

- Name `$lookup`'s `as` output after the related collection or result, such as
  `orderItems`. It creates an array field and overwrites an existing field with
  the same name, so check for collisions.
- User-defined aggregation variables (`$lookup.let`, `$let`, and `as` in
  `$map`/`$filter`) must start with a lowercase ASCII letter or a non-ASCII
  character, then letters, digits, or `_`. `orderId` works; `OrderId` and
  `_orderId` are rejected and the pipeline fails. MongoDB system variables use names such as `$$ROOT` and `$$NOW`; do not
  treat their uppercase style as a requirement for application fields.
- For temporary fields created during a pipeline, use a clear name and remove
  internal-only fields before returning results when necessary. Prefixes such
  as `_` or `tmp` are optional conventions, not MongoDB rules.

## MongoDB users, roles, and deployment labels

These names are separate from database and collection names. Use clear,
non-personal names and follow the team's identity and infrastructure standards.

| Object | Suggested pattern | Example | Notes |
| --- | --- | --- | --- |
| Service user | `<service>_<environment>_<purpose>` | `orders_prod_readwrite` | MongoDB usernames are scoped to an authentication database. Never include a password or secret in a name. |
| Custom role | `<resource><AccessLevel>` or the team's role style | `ordersReadWrite` | MongoDB has built-in role names, but custom role names are application-defined. Grant only the permissions needed. |
| Replica set | Short application/environment label | `orders-prod-rs01` | The replica set configuration name must match `replication.replSetName` / `--replSet`; use the same value consistently across members and clients. |
| Atlas cluster | Short stable deployment label | `orders-prod-01` | At most 64 characters (23 in peering-only mode), starting with a letter or digit; the first 23 must be unique in the project. Put every hyphen within the first 21 characters: the pattern below rejects a later or trailing hyphen. Prefer 22 characters or fewer. Do not include sensitive information. |

Atlas publishes this cluster-name pattern:
`^[a-zA-Z0-9][a-zA-Z0-9-]{0,21}(?<!-)\w{0,42}$`.

MongoDB does not prescribe universal naming patterns for service users, custom
roles, or replica sets. Treat the examples as recommendations and confirm
current limits for the MongoDB Server version or Atlas configuration in use.

## Quick review checklist

- Is this a server-enforced restriction, a deployment limit, or a project
  recommendation? Label it accurately.
- Does the case style match the application and the rest of the schema?
- Is the name descriptive, stable, and free of secrets or personal data?
- Does the full database/collection namespace fit the correct byte limit?
- Are `.` and `$` avoided in ordinary field names?
- Does the name reflect meaning rather than storage mechanics that may change?
- For indexes and views, was the name chosen before creation, given the rename
  restrictions?

## Official references

- [MongoDB Limits and Thresholds](https://www.mongodb.com/docs/manual/reference/limits/) — database, collection, namespace, document, and identifier limits.
- [Documents](https://www.mongodb.com/docs/manual/core/document/) and [Field Names with Periods and Dollar Signs](https://www.mongodb.com/docs/manual/core/dot-dollar-considerations/) — `_id`, document keys, and special field-name behavior.
- [Best Practices for Data Modeling](https://www.mongodb.com/docs/manual/data-modeling/best-practices/) and [Reference Data](https://www.mongodb.com/docs/manual/data-modeling/referencing/) — embedding and references.
- [Specify an Index Name](https://www.mongodb.com/docs/manual/core/indexes/create-index/specify-index-name/) — custom names and rename restrictions.
- [Views](https://www.mongodb.com/docs/manual/core/views/) — read-only behavior.
- [Time-Series Collections](https://www.mongodb.com/docs/manual/core/timeseries/timeseries-procedures/) and [Time-Series Considerations](https://www.mongodb.com/docs/manual/core/timeseries/timeseries-considerations/) — `timeField` and `metaField`.
- [Aggregation `$lookup`](https://www.mongodb.com/docs/manual/reference/operator/aggregation/lookup/) — output field and `let` variables.
- [Aggregation Variables](https://www.mongodb.com/docs/manual/reference/aggregation-variables/) — user variable name syntax and system variables.
- [Text index language field](https://www.mongodb.com/docs/manual/core/indexes/index-types/index-text/specify-language-text-index/use-any-field-to-specify-language/) — `language` and `language_override`.
- [Mongoose Models](https://mongoosejs.com/docs/models.html) — derived collection names.
- [Replica Set Configuration](https://www.mongodb.com/docs/manual/reference/replica-configuration/) — replica set name configuration.
- [Atlas cluster naming](https://www.mongodb.com/docs/atlas/tutorial/create-new-cluster/) and [Atlas Service Limits](https://www.mongodb.com/docs/atlas/reference/atlas-limits/) — cluster name restrictions.
- Atlas [Free](https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/) and [Flex](https://www.mongodb.com/docs/atlas/reference/flex-limitations/) cluster limits — shorter namespace and database names.

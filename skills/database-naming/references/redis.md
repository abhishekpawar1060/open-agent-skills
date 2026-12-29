# Redis naming conventions

Use this reference for Redis keys, fields in data structures, Pub/Sub channels,
stream consumer groups and consumers, Lua script keys, and ACL users. Redis
does not provide a built-in schema or key namespace: most naming patterns are
application conventions. Distinguish those conventions from Redis or Redis
Cluster behavior, and check the server version and deployment mode in use.

## Key behavior and a practical key pattern

Redis keys are binary-safe strings. Redis allows most bytes and punctuation in
a key, and the documented maximum key size is 512 MB. That is a hard limit, not
a useful target: long names consume memory and make commands, logs, and
diagnostics harder to use. For application names, prefer short, readable UTF-8
ASCII names without spaces or control characters.

Redis does not give keys built-in namespaces. The colon (`:`) is a documented
convention for splitting a key into readable components. A useful default
pattern is:

```text
<application>:<environment>:<entity>:<id>[:<purpose>]
```

Examples:

```text
orders:prod:order:8472
shop:prod:user:123:cart
catalog:staging:product:sku-42
```

Choose segment order once and use it consistently. Include only components
that help distinguish ownership, environment, entity, or purpose. Do not put
passwords, tokens, personal data, or other secrets in key names. If IDs may
contain the chosen separator, encode them or use a documented escaping scheme
so parsing and ACL patterns remain unambiguous.

## Key namespaces and data structures

| Object | Redis rule or behavior | Recommended naming approach | Example |
| --- | --- | --- | --- |
| Key | Unique within the selected logical database; arbitrary binary-safe string up to the documented size limit. | `<app>:<env>:<entity>:<id>[:<purpose>]` | `shop:prod:user:123:cart` |
| Hash field | Field within one hash key; field names are values, not top-level keys. | Clear attribute name in the application's usual casing; avoid repeating the key namespace. | `email`, `created_at` |
| List/set/sorted-set key | Same key rules as any other key. | Name the entity and collection purpose, not just its Redis type. | `shop:prod:user:123:recent_views` |
| Stream key | A stream is a Redis value stored under a normal key. | Name the event source or domain. | `orders:prod:events` |
| Pub/Sub channel | Separate from the Redis keyspace and logical database numbers. | Namespace by app, environment, domain, and event. | `orders:prod:payment:authorized` |
| ACL user | Usernames are case-sensitive and cannot contain spaces. | Name the service or operator identity; avoid human or secret data unless identity policy requires it. | `orders-api-prod` |

A key maps to one Redis value of one type. Reuse a key for a different data
shape only as part of a deliberate migration: commands can return `WRONGTYPE`
when the existing value has another type, and `SET` overwrites the existing
value. Avoid encoding a mutable implementation detail in the name, such as
`:hash` or `:string`, unless the type itself is part of a stable contract.

Logical database numbers provide separate keyspaces in standalone Redis, but
Redis Cluster supports only database `0`. Prefer namespaced keys over relying
on database numbers to separate applications or environments, especially when
the deployment could move to Cluster.

## Naming conventions by use

- **Entity hashes:** Name the top-level key after the entity and identifier,
  such as `shop:prod:user:123`; use concise attribute names such as `name`, `email`, and
  `created_at` inside the hash. Avoid repeating `user_` in every hash field
  unless it clarifies a nested or external schema.
- **Lists and sets:** Name the contents or relationship, such as
  `shop:prod:user:123:recent_views` or `shop:prod:article:42:liked_by`. A plural collection noun
  is helpful but not mandatory.
- **Sorted sets:** Include the ranked or scored concept when it helps clarify
  the meaning, such as `shop:prod:leaderboard:weekly` or
  `shop:prod:product:42:related`.
- **Counters:** Name the counted event or entity and its scope, such as
  `api:prod:requests:2026-12-14`; encode a time bucket only when the data model
  actually partitions counts by time.
- **Streams:** Name the event stream by its producer/domain or event family,
  such as `orders:prod:events`. Consumer-group names should describe the
  logical worker group (`billing_projection`); consumer names should identify
  one active consumer instance uniquely within that group (`worker-07`).
  Stream consumer names are case-sensitive; choose one casing convention.
- **Pub/Sub:** Channel names are not keys and Pub/Sub is not persisted keyspace
  data. Use a channel pattern such as `<app>:<env>:<domain>:<event>` and keep
  publishers and subscribers on the same documented convention. Exception:
  shard channels (`SPUBLISH`/`SSUBSCRIBE`, 7.0+) are hashed to a Cluster slot
  like keys. Put a hash tag in the channel name to co-locate it with related
  keys, and avoid one tag for all channels.
- **Lua scripts and Redis Functions:** Use the key naming scheme above for
  every key passed through `KEYS`. In Cluster deployments, scripts and
  multi-key operations must use keys in the same hash slot; do not construct
  undeclared key names dynamically in a script. Library and function names are
  engine-restricted to `[A-Za-z0-9_]+`, and function names are unique across all
  libraries. Use `<app>_<action>` such as `orders_reserve_stock`;
  `orders:reserve` and `orders-reserve` are rejected.

These are local conventions, not Redis syntax requirements. Keep field, list,
set member, stream payload, and channel naming aligned with the application's
own language conventions while making the top-level key namespace consistent.

## Redis Cluster hash tags

Redis Cluster normally hashes the entire key to one of 16,384 hash slots. A
valid non-empty substring inside the first `{...}` pair is used instead. This
hash tag lets related keys land in the same slot for multi-key commands,
transactions, or scripts:

```text
shop:prod:cart:{user-123}:items
shop:prod:cart:{user-123}:metadata
```

Use a hash tag only when operations need keys to share a slot. A broad tag
shared by too many keys can concentrate traffic in one slot and create a hot
spot; choose a tag with enough distribution for the workload. Cluster examines
the first `{` and the first `}` to its right. If there is no closing brace or
the pair is empty (`{}`), Redis hashes the entire key; a later brace pair does
not become the tag. Avoid unrelated brace pairs earlier in the name.

In standalone deployments, braces have no special routing effect. In Cluster,
keep the rest of the name structured around the tag, for example:

```text
<app>:<env>:<entity>:{<entity-id>}:<purpose>
```

## Expiration and key lifecycle

Expiration is metadata on a key, not a naming feature. Name the data by its
meaning and set the TTL with `EXPIRE`, `PEXPIRE`, or an appropriate write
command. A TTL of zero or a negative duration deletes the key immediately.
Overwriting a key with commands such as `SET` clears its existing expiration
unless the command explicitly preserves it with `KEEPTTL`; in-place updates
such as `HSET` leave the key TTL unchanged.

Use a time or version segment in the name only when separate buckets or
parallel versions are part of the actual data model, not as a substitute for a
TTL. Redis 7.4 and later also support expiration for individual hash fields;
otherwise, a key-level TTL expires the whole value.

## ACLs and namespace operations

Redis ACL key permissions use glob-style key patterns. A stable prefix such as
`orders:prod:*` can make it easier to grant a service access only to its own
keys. Choose delimiter boundaries carefully: a broad pattern like `order*`
can also match similarly prefixed applications. Redis ACL users are
case-sensitive; avoid using case alone to distinguish identities. Give users
only the commands, keys, and Pub/Sub channels they need. If a dedicated instance
uses shorter keys without app and environment, write its ACL patterns to match;
`orders:prod:*` does not cover `order:8472`.

Channels are granted separately with `&<pattern>`; new users have none by
default since 7.0. `PSUBSCRIBE` needs a granted pattern that is literally
identical, so grant each pattern subscribers will use: `&orders:prod:*` does not
permit `PSUBSCRIBE orders:prod:payment:*`.

Use prefixes to make key families discoverable, but do not treat them as
physical folders or depend on one giant enumeration. `KEYS` scans the whole
keyspace and can block the server on large datasets; use `SCAN` for incremental
keyspace iteration, and use a specific namespace pattern where possible.

`RENAME` silently overwrites an existing destination key, and in Cluster both
names must hash to the same slot. To change a key scheme in use, write both
names, backfill, move readers, then delete the old keys.

## Review checklist

- Does the key identify the application, environment, entity, and purpose
  without repeating unnecessary information?
- Are colons used consistently, with no ambiguous identifier escaping?
- Is the key concise and free of secrets or personal data?
- Will the chosen format still work if logical databases are replaced by Redis
  Cluster?
- If this is Cluster, do multi-key operations need a deliberate hash tag, and
  will that tag avoid a hot slot?
- Is key lifecycle controlled with TTL or explicit cleanup instead of encoded
  assumptions in the key name?
- Are the Redis type and logical meaning of the value stable for this key?
- Are ACL patterns narrow enough to grant access to the intended namespace?

## Official references

- [Keys and values](https://redis.io/docs/latest/develop/using-commands/keyspace/) — key formats, namespaces, maximum key size, logical databases, and expiration.
- [Redis Cluster specification](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) — hash slots, hash tags, and Cluster's database behavior.
- [Scale with Redis Cluster](https://redis.io/docs/latest/operate/oss_and_stack/management/scaling/) — multi-key operations and hash tags.
- [Redis data types](https://redis.io/docs/latest/develop/data-types/) — key-associated data structures.
- [Redis hashes](https://redis.io/docs/latest/develop/data-types/hashes/) — hash fields and field expiration version notes.
- [Redis Streams](https://redis.io/docs/latest/develop/data-types/streams/) and [`XREADGROUP`](https://redis.io/docs/latest/commands/xreadgroup/) — stream groups and consumer identities.
- [Redis Pub/Sub](https://redis.io/docs/latest/develop/pubsub/) — channels are separate from the keyspace; sharded Pub/Sub.
- [Redis ACL](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/) — users, key patterns, channels, and command permissions.
- [`EXPIRE`](https://redis.io/docs/latest/commands/expire/) — TTL behavior and expiration clearing.
- [`SCAN`](https://redis.io/docs/latest/commands/scan/) — incremental keyspace iteration.
- [Redis key namespace practices](https://redis.io/blog/5-key-takeaways-for-developing-with-redis/) — colon-delimited naming as an application convention.
- [Scripting with Lua](https://redis.io/docs/latest/develop/programmability/eval-intro/) and [`EVAL`](https://redis.io/docs/latest/commands/eval/) — script key arguments.
- [Redis Functions](https://redis.io/docs/latest/develop/programmability/functions-intro/) and [`functions.c`](https://github.com/redis/redis/blob/unstable/src/functions.c) — libraries, and the function-name character check.
- [`RENAME`](https://redis.io/docs/latest/commands/rename/) — overwrite and hash-slot behavior.
- [`KEYS`](https://redis.io/docs/latest/commands/keys/) — whole-keyspace scan complexity and command behavior.

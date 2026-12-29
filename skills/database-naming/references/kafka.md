# Apache Kafka naming conventions

Use this reference for Kafka topic names, consumer group IDs, static member IDs,
client IDs, Kafka Streams application IDs, Connect and CDC topic conventions,
record keys, headers, and schema subject naming. Separate broker-enforced
constraints from team conventions and product-specific behavior. Kafka versions,
client libraries, connectors, and schema products can differ; verify the target
cluster and deployed versions before applying a rule.

## Topic names: rules enforced by Kafka

Kafka topic names must be non-empty and no longer than 249 characters. The
supported characters are ASCII letters, digits, period (`.`), underscore
(`_`), and hyphen (`-`). The names `.` and `..` are invalid. Keep names within
this limit even if a client-side tool displays or counts them differently.

Kafka has no in-place topic rename operation. Treat the topic name as an
immutable part of the data contract. Topic configuration and partition count
can be changed separately, subject to the cluster's capabilities and operational
constraints. To change a topic name, create a replacement and migrate producers,
consumers, retained data, ACLs, and monitoring deliberately.

Periods and underscores collide. Creating `orders_created` when
`orders.created` exists is rejected, because Kafka compares names after
replacing periods with underscores (metric names collapse them the same way).
`-` is not affected. Use one separator style across a cluster.

| Topic rule | Guidance |
| --- | --- |
| Length | At most 249 characters. Leave room for prefixes and generated suffixes. |
| Character set | Use ASCII letters, digits, `.`, `_`, or `-`; avoid spaces and Unicode. |
| Empty/special names | Do not use empty names, `.` or `..`. |
| Renaming | Plan a new topic and migration; topic names cannot be renamed in place. |
| Dot/underscore collision | Do not create names that differ only by `.` versus `_`. |

Kafka has internal topics such as `__consumer_offsets`,
`__transaction_state`, and (in versions with share groups)
`__share_group_state`. Their
names and use are managed by Kafka and may depend on enabled features and
version. Do not create or modify these as application topics. A leading double
underscore is not a universal broker-reserved prefix for every user topic;
avoiding names that imitate Kafka internals is a useful local convention.

## A readable application topic pattern

For application-owned topics, use a stable hierarchy that communicates the
domain, entity or stream, and message purpose. A practical default is:

```text
<domain>.<entity>.<purpose>
```

Examples:

```text
commerce.order.events
commerce.payment.authorized
identity.user.profile
analytics.web.events
```

Choose periods or hyphens as the hierarchy delimiter and apply the choice
consistently. The examples use periods, but periods are a convention, not a
Kafka requirement. Given the period/underscore collision behavior, avoid using
underscores as an alternate delimiter in the same topic namespace.

Decide granularity before naming. Kafka orders records only within a partition,
so splitting one entity's events across topics loses their order. If consumers
need the events of one entity in order (created, paid, cancelled), use one topic
per entity stream, such as `commerce.order.events`, keyed by order ID, with the
event type in the payload or a header and a record-name subject strategy if you
use Schema Registry. Use one topic per event type, as in
`commerce.order.created`, only when cross-type ordering does not matter.

Name a topic for the durable data contract, not a transient deployment detail.
Avoid embedding a region, pod, hostname, build number, team member, or
short-lived environment unless that dimension truly defines a separate data
stream and its retention/security lifecycle. Include environment in the name
only when environments share a cluster or operational tooling needs it; cluster
isolation and ACLs are often better boundaries.

### Event, command, and lifecycle suffixes

Event names often describe a fact in past tense (`order.created`), while
commands describe requested work (`order.create`). Use a request/reply pattern
only when the application needs it and document correlation and reply routing.
These are messaging design conventions, not Kafka syntax rules. Avoid
overloading one topic with unrelated message contracts just to reduce topic
count; different events of one entity are related and can share a topic.

For state or changelog topics, use a suffix such as `.state` or `.changelog`
only when it helps operators recognize the topic's role. Set and document the
corresponding Kafka behavior, such as `cleanup.policy=compact` or
`compact,delete`; the suffix itself does not enable compaction or guarantee
that records have useful keys. For retry and dead-letter topics, follow the
framework or connector's expected names, identify the owning consumer or
pipeline when isolation requires it, and document retention and replay
procedures.

Kafka has no universal retry or DLQ scheme, with one exception: a share group's
DLQ topic (`errors.deadletterqueue.topic.name`, Kafka 4.4 docs) must start with
the broker's `errors.deadletterqueue.topic.name.prefix`, default `dlq.`. A name
such as `commerce.order.dlq` breaks that default. Spring Kafka `@RetryableTopic`
defaults to `<topic>-retry-<index or delay>` and `<topic>-dlt`. Provision topics
and ACLs for the exact names the framework generates.

A name alone grants nothing, but prefixed ACLs
(`--resource-pattern-type prefixed`) make the leading segments an authorization
boundary. Put the owning domain or team first, and use the same prefix for
topics, group IDs, and transactional IDs. End the ACL prefix with the delimiter:
`payments.`, not `payments`, which also matches `payments-internal`. Enforce
patterns with prefixed ACLs or `create.topic.policy.class.name`. Add a sensitivity
label to a name only when a policy or operating model depends on it, and never
put secrets or personal data in names.

## Consumer and client identifiers

| Identifier | What it identifies | Recommended approach |
| --- | --- | --- |
| `group.id` | A logical consumer group whose members coordinate consumption and share committed offsets | Stable name for the logical subscription, such as `billing.ledger-writer`; use a different ID when an independently progressing subscription is intended. |
| `group.instance.id` | One static member identity within a consumer group | Optional; assign a stable, non-empty, group-unique value to a deployment instance only when static membership is deliberately configured. |
| `client.id` | A client identity used for request tracking, logs, and metrics | Readable service/component name; add an instance identifier only when it improves diagnosis and remains operationally manageable. |
| Kafka Streams `application.id` | A Streams application identity and basis for its consumer group and internal resources | Stable across replicas of one logical application; unique for independent applications that need separate state and offsets. |

Keep `group.id` stable across restarts of the same logical consumer. A random
group ID on every process start creates a new subscription identity and does not
reuse that group's committed offsets. The resulting starting position depends
on the configured offset reset policy and available offsets; it is not always a
simple reset to the beginning.

Static membership (`group.instance.id`) can reduce rebalances caused by
transient restarts when the same instance identity returns. IDs must be
non-empty and unique among active members of the group. Do not assign the same
static ID to simultaneous replicas, and do not use unstable pod identities if
the intended deployment behavior expects identity to survive a restart.

`client.id` is useful for observability, but Kafka does not require it to be
globally unique. Avoid making it so granular that dashboards and metrics become
high-cardinality. Use an instance suffix only when it distinguishes clients
that operators actually need to inspect.

`client.id` is also a quota key. All clients with the same (user, client-id)
share one quota, so adding or changing an instance suffix can bypass or multiply
that quota. Check `kafka-configs.sh --describe --entity-type clients` before
changing it.

### Kafka Streams `application.id`

Kafka Streams uses `application.id` as the default consumer `group.id`, a client
ID prefix, a local state directory component, and a prefix for application
internal topics. All instances of one logical application must share the same
ID; separate applications that should not share state or offsets need different
IDs. Changing it intentionally creates a separate application identity and
can cause reprocessing or new state to be built, depending on input offsets and
configuration. Treat a change as a data migration decision.

Kafka Streams generated internal topic names are implementation details and
should not be assumed stable across versions or topology changes. Where the
Kafka Streams version provides explicit internal resource naming, prefer
declared names for resources that are operationally important and verify the
version's requirements.

## Connect, CDC, and generated topics

Kafka Connect distributed workers use configured topic names for worker state:
`config.storage.topic`, `offset.storage.topic`, and `status.storage.topic`.
These names are chosen in worker configuration; they are not universal fixed
names. Configure them according to the Kafka release's requirements for
partition count, replication, and compaction, and keep them distinct from
application data topics. Do not manually produce application records to these
worker state topics.

The worker `group.id` must not match any consumer group ID. A sink connector
consumes as group `connect-<connector-name>` unless overridden, so renaming the
connector abandons its committed offsets. Pin the old group with
`consumer.override.group.id` when renaming. Include these names in ACLs and lag
alerts.

Debezium default data topics differ by connector:

| Connector | Default topic |
| --- | --- |
| PostgreSQL, Oracle | `<topic.prefix>.<schema>.<table>` |
| MySQL | `<topic.prefix>.<database>.<table>` |
| SQL Server | `<topic.prefix>.<database>.<schema>.<table>` |

The SQL Server docs' pattern line omits the database, but their examples and the
connector source include it. Characters that are invalid in topic names are
replaced with `_`, so tables `a$b` and `a_b` can land in the same topic. With
MySQL, SQL Server, and Oracle, a topic named exactly `<topic.prefix>` can also
carry schema-change events (`include.schema.changes`).

Connector configuration, topic naming
strategies, and transformations can change these formats. Treat generated CDC
topics as an integration contract: choose a stable, descriptive prefix, account
for schema and table identifiers, and verify the exact output with the
connector/version and source database in use.

MirrorMaker 2 names replicated topics `<source-cluster-alias>.<topic>` by
default, so `commerce.order.events` becomes `us-west.commerce.order.events`. Keep
aliases short and without dots, reserve their length, and make sure prefixed
ACLs and regex subscriptions on the target account for the alias. Changing the
separator to `_` can cause collisions after normalization.

Generated names must still fit Kafka's topic constraints. Review prefixes and
suffixes together with the longest expected schema/table or connector name,
and reserve length for transformations or framework-generated identifiers.

## Record keys, fields, headers, and schema subjects

Kafka brokers treat record keys, values, and headers as bytes. They do not
enforce a universal case style or field naming scheme. Match the producer's
serialization format and the consuming services' schema conventions. For
structured payloads, choose one style such as `snake_case` or `camelCase` per
contract and avoid changing it without a schema evolution plan.

When records represent changes to an entity, a stable entity identifier as the
record key is often useful: records with the same key are normally routed to
the same partition by the default keyed partitioning behavior, which supports
per-key ordering and log compaction use cases. This depends on the partitioner,
serializer, and partition count. Increasing partitions can change future key
routing, so do not promise permanent key-to-partition placement without a
specific partitioning design. Null keys are valid Kafka records; compaction use
cases should intentionally select suitable keys.

Header names are application or protocol conventions. Use a documented,
consistent style and avoid duplicating fields without a clear consumer need.
If using CloudEvents, follow the CloudEvents Kafka binding's header rules
rather than inventing a competing format.

Schema Registry subject names are a separate namespace from Kafka topic names
and are product-specific. Recent Confluent clients default to
`AssociatedNameStrategy` (Java 8.0.4, 8.1.2, 8.2.2, 8.3.0 and later): it uses the
topic's explicit subject association if one exists, otherwise
`TopicNameStrategy` (`<topic>-key`, `<topic>-value`), which was the default on
earlier clients. The optional
`TopicRecordNameStrategy` uses `<topic>-<fully-qualified-record-name>`, and
`RecordNameStrategy` uses the fully qualified record name. Select a strategy
based on schema reuse and compatibility boundaries, and coordinate it with
consumers and schema compatibility policy. Do not infer subject names from a
Kafka topic unless the configured strategy is known.

## Topic rename and migration checklist

Since a topic name cannot be changed in place, treat renaming as a controlled
migration:

1. Create the destination topic with reviewed partitions, replication,
   retention/compaction, ACLs, and monitoring.
2. Decide whether existing records must be copied, replayed, or intentionally
   left behind, and define how to handle writes during migration.
3. Update producers and consumers, including Connectors, Streams applications,
   schema subjects, dashboards, alerts, and access policies.
4. Verify offsets, ordering assumptions, lag, duplicates, and rollback behavior.
5. Retire the old topic only after its retention and ownership requirements are
   met.

## Review checklist

- Is the topic name within the 249-character limit and allowed character set?
- Could it collide with another name after period-to-underscore normalization?
- Does it describe a stable data contract rather than a deployment instance?
- Are internal topics kept separate from application-owned topics?
- Are group IDs stable for the intended subscription, and are static member IDs
  unique if configured?
- Is the Streams `application.id` stable across replicas and isolated across
  independent applications?
- Are framework-generated topic conventions and Connect state topic settings
  verified against the deployed versions?
- Are compaction, retention, ACLs, and key semantics configured explicitly
  rather than implied by the name?
- If the name must change, is there an explicit migration plan?

## References

- [Apache Kafka: Basic Kafka Operations](https://kafka.apache.org/44/operations/basic-kafka-operations/) - topic naming limits and internal topic operations.
- [Apache Kafka source: `Topic.java`](https://github.com/apache/kafka/blob/trunk/clients/src/main/java/org/apache/kafka/common/internals/Topic.java) - current topic validation and dot/underscore normalization.
- [Apache Kafka source: `ReplicationControlManager.java`](https://github.com/apache/kafka/blob/trunk/metadata/src/main/java/org/apache/kafka/controller/ReplicationControlManager.java) - topic-name collision checks in the controller.
- [Apache Kafka source: `TopicCommand.java`](https://github.com/apache/kafka/blob/trunk/tools/src/main/java/org/apache/kafka/tools/TopicCommand.java) - CLI warning about period/underscore collisions.
- [Apache Kafka Consumer Configs](https://kafka.apache.org/44/configuration/consumer-configs/) - `group.id`, `group.instance.id`, and offset reset behavior.
- [Apache Kafka Producer Configs](https://kafka.apache.org/44/configuration/producer-configs/) - `client.id` behavior.
- [Apache Kafka: Multi-Tenancy](https://kafka.apache.org/44/operations/multi-tenancy/) - hierarchical names and prefixed ACLs.
- [Apache Kafka Broker Configs](https://kafka.apache.org/44/configuration/broker-configs/) - share-group DLQ prefix and topic creation policy.
- [Apache Kafka Design](https://kafka.apache.org/44/design/design/) - client quotas keyed by user and client ID.
- [Apache Kafka: Geo-Replication](https://kafka.apache.org/44/operations/geo-replication-cross-cluster-data-mirroring/) - MirrorMaker 2 topic renaming.
- [Spring Kafka retry topic naming](https://docs.spring.io/spring-kafka/reference/retrytopic/topic-naming.html) - generated retry and DLT names.
- [Kafka Streams configuration](https://kafka.apache.org/44/streams/developer-guide/config-streams/) - `application.id` and its scope.
- [Kafka Streams topic management](https://kafka.apache.org/44/streams/developer-guide/manage-topics/) - application internal topics and naming behavior.
- [Kafka Connect configuration](https://kafka.apache.org/44/configuration/kafka-connect-configs/) and [User Guide](https://kafka.apache.org/44/kafka-connect/user-guide/) - worker state topic settings and requirements.
- Debezium connectors for [PostgreSQL](https://debezium.io/documentation/reference/connectors/postgresql.html), [MySQL](https://debezium.io/documentation/reference/stable/connectors/mysql.html), and [SQL Server](https://debezium.io/documentation/reference/stable/connectors/sqlserver.html) - default topic names, sanitization, and routing.
- [Confluent Schema Registry subject naming strategies](https://docs.confluent.io/platform/current/schema-registry/fundamentals/serdes-develop/index.html) and [explicit topic-subject associations](https://docs.confluent.io/platform/current/schema-registry/fundamentals/explicit-topic-subject-associations.html) - product-specific subject naming formats and the current default.
- [CloudEvents Kafka protocol binding](https://github.com/cloudevents/spec/blob/main/cloudevents/bindings/kafka-protocol-binding.md) - Kafka header mapping for CloudEvents.

# Protocol-specific API design guidance

Identify the API family before using these notes. These are selected decision prompts, not complete protocol tutorials. Follow the project's chosen style and current specification/tool support.

## HTTP and REST-style APIs

Read the [HTTP semantics RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) before defining behavior that depends on methods, status codes, conditional requests, or retries, and [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html) for caching.

- Model stable domain concepts and client workflows. Resource-oriented paths are useful when the domain has resources; actions can still be appropriate for operations that do not map cleanly to resource CRUD.
- Choose method semantics deliberately. GET should remain safe; PUT and DELETE have idempotent semantics under HTTP. Do not mark a side-effecting POST as safely repeatable without an explicit deduplication contract.
- For read-only queries too large or too sensitive for a URL, the standard method is QUERY ([RFC 10008](https://www.rfc-editor.org/rfc/rfc10008.txt), June 2026): safe, idempotent, and cacheable, with a body and a mandatory `Content-Type`. OpenAPI models it natively only from 3.2. Confirm that every gateway, WAF, CDN, framework, and client generator in the path accepts it. Otherwise use `POST /things/search` and document it as read-only and retryable.
- Use status codes according to HTTP meaning. Add a consistent body format for API-specific details if useful; [RFC 9457 Problem Details](https://www.rfc-editor.org/rfc/rfc9457.html) is one standard option, not mandatory for all APIs.
- For collections, choose offset/page or cursor/token based on stable ordering, concurrent changes, random page access, dataset size, and query cost. Cap page sizes. Document whether total counts are exact or expensive.
- Define validation, concurrency conflicts, conditional updates, cache behavior, and retry guidance when clients need them.
- OpenAPI describes HTTP interface contracts, including operations, schemas, responses, and security. Keep the document aligned with the service; do not treat OpenAPI compliance as proof the API design is good.
- Version placement, field casing, envelopes, and hypermedia conventions vary among established APIs. Follow explicit local/product guidance and explain consequences rather than mandating one style.

## RPC and gRPC

Use the service definition and message schema as the contract; for gRPC, that commonly means Protocol Buffers and service/method definitions.

- Design service methods around consumer capabilities and stable domain resources. Standard Get/List/Create/Update/Delete patterns can improve predictability when they fit, while custom methods should name a meaningful domain operation.
- Define field presence, optionality, update masks, validation, and error status/details explicitly. Do not assume default-valued fields mean the same thing as omitted fields.
- For List methods, document page-size bounds, continuation token behavior, filters, ordering, and consistency assumptions. A continuation token should not expose private implementation state.
- Preserve schema compatibility rules, including protobuf field-number history and the consequences of reusing or changing fields. Consult the schema format's official compatibility rules and project tooling before changing a published contract.
- Distinguish a transport-level failure from a domain error. Define retryability and idempotency for methods, especially when clients may retry after deadlines or connection loss.
- For long-running work, define an operation/status resource or the local equivalent and its completion, cancellation, and retention behavior.

Useful starting points: [Google API Design Guide](https://cloud.google.com/apis/design), [AIP-121 resource-oriented design](https://google.aip.dev/121), [AIP-158 pagination](https://google.aip.dev/158), [AIP-193 errors](https://google.aip.dev/193), and [AIP-180 compatibility](https://google.aip.dev/180). These are detailed Google conventions rather than universal RPC requirements.

## GraphQL

- Model a client-facing graph of domain types and relationships rather than translating each REST endpoint into a query field.
- Design input and output types, nullability, mutations, and field naming around actual client use. Nullability determines how execution errors propagate and should be intentional.
- Authorize access at the business/object/field boundary as appropriate; hiding a field in a client or schema is not a substitute for enforcing access in execution.
- Bound work from client-controlled queries: pagination, nesting/depth, batching, expensive resolvers, and response size. Consider N+1 query patterns and resolver fan-out.
- Define pagination consistently and return enough connection metadata for clients to continue safely. Cursor design should account for stable ordering and concurrent changes.
- Document GraphQL error behavior, including when partial data may accompany field errors. Do not map every domain failure to the same transport-level failure. Put expected domain outcomes in the schema (result unions or typed payload errors) and keep `errors` for faults.
- "GraphQL always returns 200" is out of date. In the [GraphQL over HTTP draft](https://github.com/graphql/graphql-over-http/blob/main/spec/GraphQLOverHTTP.md), `application/graphql-response+json` uses 4xx/5xx for request errors (no `data`) and 2xx when `data` is non-null; the draft currently recommends 294 for data plus errors. Clients of legacy `application/json` commonly expect 200, so do not change their status codes silently. The codes have moved between drafts: check what the project's server library emits before promising one.
- Prefer compatible schema evolution where feasible, but do not assume “GraphQL is versionless” means breaking changes are impossible or unimportant. Track deprecated fields and actual client usage.

Useful starting points: [GraphQL specification](https://spec.graphql.org/), [GraphQL best practices](https://graphql.org/learn/best-practices/), [schema design](https://graphql.org/learn/schema-design/), [authorization](https://graphql.org/learn/authorization/), and [pagination](https://graphql.org/learn/pagination/). GraphQL's own practice pages note where choices are outside the core specification and may vary.

## Event-driven APIs, webhooks, and streaming

- Distinguish a command (a request for an action) from an event (a fact that occurred). Name messages and channels/topics to make direction, ownership, and domain meaning clear.
- Define message schemas, required metadata, identifiers/correlation, timestamps, version/evolution rules, and sensitive data handling.
- State delivery assumptions: at-most/at-least-once or other guarantees, ordering scope, duplicate handling, retry/backoff, replay, retention, dead-letter behavior, and consumer offsets/acknowledgements as relevant.
- Design for idempotent consumers where duplicates can occur. Do not promise “exactly once” without specifying the full boundary and failure model that supports it.
- For webhooks, document event types, payloads, signature verification, secret rotation, retry schedule, timeout expectations, duplicate delivery, replay protection, and how consumers acknowledge receipt.
- For a new webhook producer, start from [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md) rather than a custom scheme. Sign id + timestamp + raw body; signing the body alone gives no replay protection. Keep the id stable across retries as the consumer's dedup key, and allow several signatures in the header so secrets can rotate. Tell consumers to verify the raw bytes before parsing JSON, with a timestamp tolerance. When sending, do not follow redirects, and block internal addresses at connection time (SSRF).
- Bound message sizes and consumer work. Consider backpressure, quotas, partitioning, and poison messages.
- Use [AsyncAPI](https://www.asyncapi.com/docs/reference/specification/latest) for a machine-readable message-driven API contract when it fits. In OpenAPI, use `callbacks` when a specific operation supplies the callback URL, and the top-level `webhooks` field (3.1+, absent in 3.0) for deliveries registered out of band, such as in a dashboard. Neither describes broker semantics: use AsyncAPI protocol bindings for channels, partitions, and consumer groups, and state ordering and delivery guarantees in prose.

## Choosing an API style

When the style is open, compare options against the consumer workflow instead of ranking technologies universally:

| Need or constraint | Questions to investigate |
| --- | --- |
| HTTP resource API | Do clients need broad interoperability, cacheable resource representations, and ordinary HTTP tooling? |
| RPC/gRPC | Is strongly typed service-to-service interaction, code generation, streaming, or protobuf ecosystem integration important? How are browser/external consumers served? |
| GraphQL | Do clients need flexible graph traversal and field selection across related data? How will authorization and query cost be bounded? |
| Events/streaming | Do producers and consumers need temporal decoupling, fan-out, replay, or continuous updates? What delivery and ordering guarantees are actually needed? |

It is valid to combine styles behind clear boundaries. Avoid adding a gateway, API management layer, or multiple interface paradigms unless they address a concrete consumer or operational need.

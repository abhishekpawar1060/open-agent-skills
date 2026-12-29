# API lifecycle and operational design

Use these notes when the API's behavior under failure, concurrency, scale, or change affects client correctness. They are design prompts; apply only the parts relevant to the contract and its consumers.

## Retry safety and uncertain outcomes

An HTTP request can time out after the server committed a change but before the client received the response. A transport error therefore does not prove that an operation failed.

- Classify operations by their actual effects and the protocol's method semantics. For HTTP, RFC 9110 defines safe and idempotent methods. An implementation must preserve those meanings.
- For a retryable create/payment/command operation, specify a deduplication mechanism where needed: key scope, retention window, binding to caller and operation, handling of same-key/different-payload requests, concurrent duplicates, and what response is replayed. Without a house convention, the current draft's defaults are reasonable: missing required key 400, same key with a different payload 422, original still in progress 409.
- Record the key in the same transaction as a local database effect. For an external effect such as a payment provider, first persist the key as in progress, and pass a stable idempotency key downstream so a crash can be reconciled.
- State whether a client may retry after timeout, connection loss, or selected server responses. Define backoff guidance and whether `Retry-After` is supported. Do not advise retrying validation, permission, or other non-transient errors unchanged.
- An idempotency key does not create exactly-once execution across arbitrary systems. Explain the system boundary and remaining failure cases.
- The IETF `Idempotency-Key` work is an Internet-Draft unless the datatracker shows it has become an RFC. Treat it as evolving guidance and check status before relying on it. It defines the value as a quoted string (`Idempotency-Key: "8e03978e-..."`), while several established APIs accept bare values; document which you accept.

## Concurrency and conditional changes

When multiple clients can update the same state, define what happens when they act on stale data.

- Choose an explicit model: last-write-wins, optimistic concurrency, merge, append-only events, or another domain-appropriate rule.
- For HTTP, validators such as `ETag` with `If-Match` can make conditional updates explicit. Define how a stale precondition is reported and whether clients should re-read and reconcile. Return 412 for a stale `If-Match`, and 428 when the header is mandatory but missing; making it optional leaves lost updates possible. `If-Match` uses strong comparison, so a `W/"..."` tag never matches and every write fails. Issue strong ETags for writable resources, derive them from a version or revision column, and test through the real proxy or CDN in case it weakens or strips them.
- Clarify whether `PUT` replaces the full representation, whether `PATCH` applies a documented patch format, and which fields are writable. Do not leave omission, `null`, and deletion behavior ambiguous. `application/merge-patch+json` (RFC 7396) is the simple default, but `null` means delete and arrays are replaced whole. If clients must store an explicit null or edit array elements, use JSON Patch (RFC 6902), an update mask, or a sub-resource. Declare the patch media type in the contract.
- A successful status should say whether the submitted state was fully applied, accepted for later processing, or partially applied.

## Long-running operations and cancellation

For work that outlives a request, model acceptance, execution, and completion separately.

- Define how the client obtains an operation handle and polls or subscribes to progress. Document terminal states, result retrieval, failure details, and operation-record expiry.
- Define cancellation as a best-effort request or a guarantee only if the system can enforce it. Cancellation of an RPC or HTTP connection does not necessarily roll back server-side effects.
- Specify whether repeating the submission creates duplicate work and how the client can safely recover if it loses the initial response.
- Set deadlines/timeouts at the client and service boundary. In gRPC, propagate deadlines and cancellation, but document that already committed effects may remain.

## Collections, query cost, and limits

Collection design is both a usability and resource-control decision.

- Choose offset/page pagination when random page access and a relatively stable dataset make it suitable. Choose cursor/token pagination when deep offsets or concurrent changes make position-based pages unreliable or costly.
- Document maximum and default page sizes, continuation behavior, ordering guarantees, and behavior when the collection changes between pages. Tokens should be opaque to clients and scoped so they cannot grant access to another caller or tenant.
- Paginate collections from the first release: adding a default page size later silently truncates results for existing clients, so it is a breaking change even though the new field is additive. State that only a missing or empty next token ends iteration, never a short or empty page. Reject a token replayed with different filter or sort parameters. End the sort with a unique key (`created_at, id`). Re-authorize on every page; the token is a position, not a permission.
- Define filter and sort syntax, supported fields, invalid-query behavior, and cost constraints. Avoid promising arbitrary combinations if the backend cannot execute them predictably.
- Publish limits that clients need to handle: request/body size, batch size, query complexity, concurrent work, rate quota, and relevant response headers. Derive values from capacity, fairness, cost, and abuse risk.
- Gateway throttles and quotas are operational controls, not precise timing guarantees. For example, AWS API Gateway documents configured rate and burst limits as best-effort targets; publish usable client behavior rather than implying a universal exact threshold.

## Tenant boundaries and data isolation

If the API is multi-tenant, tenant context is part of the security and routing contract.

- Identify where tenant context comes from (verified identity claims, host, path, or an explicit header) and which source is authoritative. Never treat an untrusted client-supplied tenant identifier as authorization by itself.
- Authorize tenant access for every operation and object, including nested resources, batch items, callbacks, and background jobs. Test attempts to swap identifiers and parent relationships.
- Consider whether tenant selection belongs in resource paths or identity context based on discoverability, routing, caching, and client needs. Do not present one placement as universally more RESTful or secure.
- Ensure cache keys, logs, traces, idempotency records, and continuation tokens cannot mix tenant data. Avoid putting sensitive tenant identifiers or credentials into public URLs without a clear reason.
- Define tenant-specific limits or fairness controls where workloads and service commitments require them.

## Observability and supportability

Observability helps operators diagnose behavior; it does not replace clear API semantics.

- Correlate requests across service boundaries using the project's tracing standard and propagate context safely. Prefer established trace-context formats when supported instead of inventing parallel headers.
- Define which support identifier is returned to a caller and how it maps to internal traces. Do not expose secrets, raw stack traces, or sensitive internal topology.
- Capture metrics for latency, errors, saturation, throttling, and important business outcomes with bounded-cardinality labels. Avoid using raw user or tenant IDs as metric dimensions.
- Make logs and traces consistent with the data classification and retention policy. Redact credentials and sensitive payload fields.
- Document operationally meaningful behavior such as service limits, maintenance windows, status pages, and support channels when these are part of the consumer promise.

## Compatibility, versions, and deprecation

Compatibility is determined by consumers and tooling, not only by whether a JSON document still parses.

- Inventory consumers and their release cadence. Public and partner clients usually cannot coordinate upgrades with the provider; internal clients may still be independently deployed.
- Assess field removal, type/format changes, new required inputs, enum expansion, changed defaults, ordering, error behavior, and serialization changes against actual client behavior and generated SDKs. An additive field can break strict decoders or exhaustive enum switches.
- Choose version placement and granularity according to client selection, cache behavior, generated code, support cost, and release policy. URI, query, header, media type, and no-explicit-version strategies each have tradeoffs.
- Separate API version from contract/document revision and implementation release. State what a version promises and how long it is supported.
- For protobuf, never reuse field numbers; reserve deleted numbers/names and check the official compatibility rules. Binary wire compatibility does not automatically guarantee source, JSON, or semantic compatibility. If messages are also served as JSON (gateway or transcoding), field and enum-value names are part of the wire contract: removing a field, or renaming one without pinning the old name via `json_name`, breaks default parsers. Use a JSON-aware breaking-change rule set.
- Deprecation needs a replacement path, dates or support window, migration examples, contact/announcement route, and visibility into remaining usage. RFC 9745's `Deprecation` field can signal a date but does not itself define migration or retirement. The header formats differ: `Deprecation: @1688169599` (Unix date, not `true` and not an HTTP-date) but `Sunset: Sun, 30 Jun 2024 23:59:59 GMT`. Sunset must not be earlier than Deprecation. Add a `Link` with `rel="deprecation"` to the migration guide.
- Keep the contract as a reviewed source of truth (or generate it from the source of truth) and run compatibility checks in the normal change workflow. A syntactically valid OpenAPI or AsyncAPI file cannot prove runtime compatibility.

## API definition and deployment boundaries

- OpenAPI, protobuf, GraphQL SDL, and AsyncAPI describe different contract surfaces. Pick versions supported by the project's toolchain and keep prose, examples, generated clients, and implementation behavior aligned.
- Treat schema validation, style linting, compatibility comparison, consumer-driven contract tests, and runtime tests as separate evidence. Say which checks ran and what they cannot establish.
- Gateway routing, deployment stages, authentication enforcement, quotas, and rollout controls can affect client behavior, but their configuration is not automatically part of the API contract. Include operational details when consumers rely on them.
- Promote contract and implementation changes through an environment strategy that supports validation and rollback where needed. Define how an incompatible change is prevented from reaching consumers unexpectedly.

## Sources

- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) and [RFC 9745: Deprecation HTTP Response Header](https://www.rfc-editor.org/rfc/rfc9745.html)
- [AIP-158: Pagination](https://google.aip.dev/158)
- [gRPC deadlines and cancellation](https://grpc.io/docs/guides/deadlines/)
- [Protocol Buffers: Updating a message type](https://protobuf.dev/programming-guides/proto3/#updating)
- [Microsoft Azure API design guidance](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
- [AWS API Gateway throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html)
- [OWASP API Security Top 10 (2023)](https://api-security.owasp.org/editions/2023/en/0x03-introduction/)
- [OpenTelemetry context propagation](https://opentelemetry.io/docs/concepts/context-propagation/)

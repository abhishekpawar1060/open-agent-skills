# API contract checklist

Use this for a broad contract design or review. For a narrow change, inspect only relevant areas. A checklist item prompts investigation; report it as a defect only when the contract, source, or consumer impact supports that conclusion.

## Consumers and scope

- Who calls the API, from what environment, and what user or system workflow must it support?
- Is it public, partner-facing, internal, or limited to coordinated clients? What compatibility promise follows?
- What are the expected latency, availability, throughput, consistency, and data sensitivity needs?
- Is the API boundary clear? Does the contract expose domain concepts clients need, or implementation details that will make internal changes leak into the API?
- Is the proposed scope sufficient for the task without speculative operations or fields?

## Domain model and contract shape

- Do resources, types, operations, identifiers, and relationships match the domain and consumer tasks?
- Are names consistent, unambiguous, stable, and idiomatic for the selected protocol and existing API?
- Are field types, formats, units, precision, length, requiredness, nullability, defaults, and mutability defined where they affect clients? In new contracts, send 64-bit integers that can exceed 2^53 (IDs, large counters or amounts) as strings in JSON: JavaScript clients silently round them, and ProtoJSON already emits int64/uint64 as strings. Changing an existing numeric field to a string is a breaking change.
- Are identifiers opaque or structured by contract? Do not encourage clients to parse internal identifiers unless that format is deliberately public and stable.
- Are enums, unions, extensible fields, and unknown values designed so consumers can handle expected evolution?
- Do request/response examples conform to the schema and use realistic values without exposing secrets or personal data?
- Are business invariants described where schema constraints cannot express them?

## Operations and state behavior

- Does each operation have a clear purpose and target? Are standard operations consistent across similar resources?
- Are state transitions, preconditions, conflict behavior, and partial updates explicit?
- Are method/result semantics correct for the protocol? For HTTP, account for safe/idempotent methods, status codes, conditional requests, and caching where applicable.
- Can clients safely retry after timeouts or uncertain outcomes? If deduplication or idempotency keys are used, define scope, retention, request matching, concurrent duplicate behavior, and replayed response behavior.
- For long-running work, distinguish accepted from completed. Define how clients check status, cancel if possible, and learn terminal errors or expiration.
- Are pagination, filtering, ordering, search, and partial-response behavior required? If provided, define bounds, continuation, ordering stability, filter syntax, and whether totals are exact, estimated, or unavailable.
- Are rate limits, payload sizes, query complexity, and expensive business flows bounded based on capacity, fairness, cost, and abuse risk?

## Errors and validation

- Are normal failures mapped consistently to the protocol's error model?
- Do errors provide stable machine-readable identifiers and enough actionable context for clients while avoiding internal or sensitive details?
- Are validation failures distinguishable from authentication, authorization, conflict, missing resource, throttling, and server failures?
- Do response status and body agree? Can clients reliably tell whether an operation completed, partially completed, or was not accepted?
- Are schema-level validation, business-rule validation, and authorization treated as distinct checks?
- If retries are suggested, is retry safety and timing clear? Do clients know when they must correct a request instead of retrying unchanged?

## Security and privacy

- What identity is authenticated, and where? What authorization is required for each operation and each object/property returned or changed?
- Can a caller access another tenant's or user's object by changing an identifier, field, parent, or operation?
- Are client-writable fields allowlisted? Can mass assignment or excess data exposure occur?
- Are untrusted inputs and upstream responses bounded and validated? Are URLs, redirects, file paths, parsers, and third-party services handled safely where relevant?
- Are secrets, tokens, and sensitive fields excluded from URLs, error payloads, examples, and unsafe logs?
- Are abuse controls proportional to resource consumption and business impact? Consider query depth/cost, batch size, upload size, expensive integrations, and sensitive workflows.
- If webhooks are involved, how are sender authenticity, replay, retries, duplicate deliveries, and destination validation handled?
- Treat this checklist as API design review, not as a substitute for a scoped threat model or security assessment.

## Compatibility and lifecycle

- What changes are breaking for real clients and generated tooling? Consider field removal/rename/type changes, enum additions, requiredness, defaults, response variation, ordering, and error behavior.
- Is the stability level and versioning strategy explicit and aligned with the ecosystem? Avoid assuming all APIs should use URL versions or all should avoid versions.
- Is the machine-readable contract versioned with its implementation and checked for incompatible changes?
- When deprecating a feature, are clients told what is affected, why, when, and how to migrate? Are timelines based on actual consumers and support commitments?
- Does retirement include replacement guidance, support ownership, observability of remaining usage, and a clear shutdown process?

## Documentation and developer experience

- Can a new consumer discover the API, understand the authentication setup, and complete a common workflow from the available docs?
- Are operations, parameters, schemas, errors, limits, pagination, retry semantics, and examples described where consumers need them?
- Are names and patterns consistent across endpoints so learning one operation helps with another?
- Are there practical sample flows or mocks/contract tests to validate the API from the consumer side?
- Is documentation generated from or checked against the contract where possible, without assuming generation replaces explanation?

## Verification and review findings

- Validate the contract format against the repository's supported version and toolchain.
- Where available and relevant, run lint/style rules, breaking-change comparison, schema validation, contract tests, and consumer-flow tests.
- Check that implementation behavior matches the contract, especially authorization, error responses, pagination limits, retries, and asynchronous completion.
- In a review, report each confirmed finding with location, evidence, impact, and a proportionate correction. Keep questions and subjective preferences separate.
- State exactly which validation or tests ran; a schema/linter pass is not proof of functional correctness or security.

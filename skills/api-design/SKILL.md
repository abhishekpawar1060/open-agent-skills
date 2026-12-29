---
name: api-design
description: Design, change, or review API contracts for HTTP/REST, gRPC/protobuf, GraphQL, webhooks, and events. Use when adding or changing endpoints, .proto messages, OpenAPI or GraphQL schemas, or payloads; checking whether a contract or schema change is safe to ship to existing clients; or deciding errors and status codes, pagination, idempotency and retries, long-running jobs, authorization, versioning, or deprecation.
license: MIT
metadata:
  version: "0.3.0"
---

# API Design

Design a contract that fits its consumers, protocol, and lifecycle. Start from the jobs clients need to complete and the guarantees they rely on. Follow an existing API style guide when one applies. Treat conventions from another organization as options with tradeoffs, not defaults.

## Workflow

1. **Identify context.** Determine the consumers, use cases, trust boundaries, API style, existing contract, and compatibility expectations. Read nearby definitions and repository guidance. If the user has not chosen an API style, compare the plausible styles only when the choice affects the design.
2. **Model the contract.** Define the domain concepts, resources or types, operations, identifiers, relationships, and state transitions. Keep the public contract focused on client needs; do not mirror internal database or implementation structure without a clear reason.
3. **Specify observable behavior.** Define request and response shapes, required/optional/null behavior, validation, success and failure outcomes, authorization, pagination, retries, concurrency, and asynchronous completion where relevant. Include limits and consistency guarantees clients need to act correctly.
4. **Plan evolution and operations.** Consider consumer compatibility, versioning and deprecation, timeouts, resource limits, retries, and observability at the depth warranted by the API's scope and stability.
5. **Write the definition and examples.** Use the project's contract format and supported version: OpenAPI for HTTP APIs, protobuf/service definitions for gRPC, GraphQL SDL for GraphQL, or AsyncAPI for message-driven interfaces. Keep schemas, examples, and prose consistent. Do not require a particular vendor tool.
6. **Validate proportionally.** Use available schema/lint and compatibility checks, then walk through representative client use cases and edge/error cases. A valid schema does not prove that runtime behavior, usability, security, or compatibility is correct. State what was and was not verified.
7. **Explain decisions.** Summarize the proposed contract, important tradeoffs and assumptions, compatibility/security implications, and checks performed. When reviewing, lead with evidence-backed findings ordered by impact; separate confirmed issues from questions and optional choices.

## Decision rules

- Prefer the user's chosen protocol and existing API conventions. For a new API with no clear style, choose from consumer workflow, interaction pattern, payload needs, operational constraints, and team ecosystem; explain the deciding tradeoff.
- Treat HTTP method and status semantics as protocol behavior, not cosmetic style. Respect method safety and idempotency properties; if clients need retry safety for a non-idempotent operation, define a deduplication contract.
- Make authorization explicit for each operation and the objects or fields it can access. Authentication alone does not establish permission to access a particular resource.
- Choose pagination, filtering, sorting, and limits from collection size, change rate, consistency, query cost, and consumer needs. Avoid arbitrary universal thresholds or rate-limit numbers.
- Preserve the existing contract unless a breaking change is explicitly requested and authorized. Compatibility depends on actual consumers and tooling; optional fields, enum changes, error shapes, and serialization behavior can still affect clients.
- A deprecation signal is not a migration plan. Specify communication, replacement path, support window, and retirement behavior when lifecycle planning is in scope.
- Do not turn every API design task into an exhaustive security audit or an API management project. Escalate depth when the design handles sensitive data, authentication, authorization, untrusted URLs, costly operations, or other meaningful threat boundaries.

## Load guidance when relevant

- For a broad design or review, read [references/contract-checklist.md](references/contract-checklist.md).
- Read [references/protocol-guidance.md](references/protocol-guidance.md) for the selected protocol family only.
- Read [references/lifecycle-and-operations.md](references/lifecycle-and-operations.md) when designing retries, concurrent updates, asynchronous work, multi-tenant boundaries, or API evolution.
- Read [references/standards-and-sources.md](references/standards-and-sources.md) when a decision needs standards context or a current source.

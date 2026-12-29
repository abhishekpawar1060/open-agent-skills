# API design standards and sources

Use the source that matches the decision. Standards define protocol and document-format behavior; company style guides make coherent organizational choices; educational and vendor articles are useful for topic discovery but do not establish universal requirements. Recheck current versions, status, errata, and local tool support when the task depends on them.

## Standards and specifications

- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) — HTTP methods, status codes, representations, idempotency, safety, and conditional requests.
- [RFC 9111: HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.html) — `Cache-Control`, freshness, validation, shared caches, and authenticated responses.
- [RFC 10008: The HTTP QUERY Method](https://www.rfc-editor.org/rfc/rfc10008.txt) — safe, idempotent, cacheable queries with a request body.
- [RFC 7396: JSON Merge Patch](https://www.rfc-editor.org/rfc/rfc7396.html) and [RFC 6902: JSON Patch](https://www.rfc-editor.org/rfc/rfc6902.html) — standard formats for partial updates.
- [GraphQL over HTTP](https://github.com/graphql/graphql-over-http/blob/main/spec/GraphQLOverHTTP.md) — draft; media types and status codes for GraphQL responses.
- [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md) — community specification for webhook signing, ids, and rotation.
- [ProtoJSON format](https://protobuf.dev/programming-guides/json/) — JSON mapping of protobuf messages and its compatibility limits.
- [RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457.html) — reusable HTTP error detail representation; optional for API-specific formats.
- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html) — machine-readable HTTP API interface description. The published latest version during initial research (2026-12-21) was 3.2.1; check compatible tools before choosing it.
- [JSON Schema specification](https://json-schema.org/specification) — JSON data structure assertions and annotations. It does not replace business validation or authorization.
- [AsyncAPI Specification](https://www.asyncapi.com/docs/reference/specification/latest) — machine-readable message-driven interface description; current docs resolved to 3.1.0 during initial research (2026-12-21).
- [GraphQL specification](https://spec.graphql.org/) — GraphQL type system, language, validation, execution, and response behavior.
- [RFC 9700: OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html) — current IETF OAuth 2.0 security recommendations, subject to ecosystem requirements and updates.
- [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html) — includes 429 Too Many Requests and the optional `Retry-After` response header; does not define a universal quota.
- [RFC 9745: Deprecation HTTP Response Header](https://www.rfc-editor.org/rfc/rfc9745.html) and [RFC 8594: Sunset HTTP Header](https://www.rfc-editor.org/rfc/rfc8594.html) — signals for deprecation and expected retirement; neither creates a complete migration policy.
- [IETF Idempotency-Key Internet-Draft](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) — an evolving draft, not an RFC as of the initial research (2026-12-21). Check its current publication status before relying on its details.
- [gRPC deadlines](https://grpc.io/docs/guides/deadlines/) and [gRPC cancellation](https://grpc.io/docs/guides/cancellation/) — deadline propagation, cancellation, and the fact that cancellation does not undo effects already made.
- [Protocol Buffers: Updating a message type](https://protobuf.dev/programming-guides/proto3/#updating) — schema evolution constraints, including field-number reuse risks.

## Comprehensive style guides

- [Google Cloud API Design Guide](https://cloud.google.com/apis/design) and [Google AIPs](https://google.aip.dev/general) — detailed, coherent guidance for resource-oriented REST/RPC APIs. Useful individual documents: [resources](https://google.aip.dev/121), [pagination](https://google.aip.dev/158), [errors](https://google.aip.dev/193), [compatibility](https://google.aip.dev/180), [stability](https://google.aip.dev/181), [versioning](https://google.aip.dev/185).
- [Azure REST API Guidelines](https://github.com/microsoft/api-guidelines/blob/vNext/azure/Guidelines.md) and [Microsoft Graph REST API Guidelines](https://github.com/microsoft/api-guidelines/blob/vNext/graph/GuidelinesGraph.md) — maintained organizational conventions. The older general `Guidelines.md` in that repository is deprecated; do not cite it.
- [Azure REST API implementation best practices](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-implementation) — operational considerations for pagination, limits, async work, reliability, and error contracts.
- [Azure Web API design best practices](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design) — resource modeling, versioning tradeoffs, partial responses, multitenancy, and tracing. Some implementation recommendations are Azure-oriented.
- [AWS API Gateway throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html) — example of provider-specific throttle controls and best-effort rate/burst targets; not a universal rate-limit specification.
- [Zalando RESTful API and Event Guidelines](https://opensource.zalando.com/restful-api-guidelines/) — comprehensive HTTP/REST and event conventions, including design, compatibility, and operations.
- [GraphQL Best Practices](https://graphql.org/learn/best-practices/) — practical guidance for authorization, pagination, schema evolution, performance, and security; not every article is a requirement of the GraphQL spec.

## Security references

- [OWASP API Security Top 10](https://api-security.owasp.org/) — API risk categories including broken object/property/function authorization, authentication, resource consumption, sensitive business flows, SSRF, misconfiguration, inventory, and unsafe API consumption.
- [OpenTelemetry context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) — cross-service context and trace propagation concepts; apply the environment's tracing standard and privacy rules.
- [OWASP Secure Code Review Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html) — focused security review process and high-risk areas.

## Research and examples (not normative)

- [Google Skills: API Design and Fundamentals with Apigee](https://www.skills.google/paths/27/course_templates/254) — API lifecycle and OpenAPI fundamentals taught through Google's Apigee platform.
- [Postman API design](https://www.postman.com/api-platform/api-design/) — consumer collaboration, API-first workflow, mocks, and lifecycle overview; no Postman dependency implied.
- [Educative: 3 Web API skills every dev needs to know](https://www.educative.io/blog/web-apis-for-devs) — topic survey covering design-first, API styles, documentation, security, and scope; some universal phrasing should be qualified.
- [Tyk: The essential API developer skills](https://tyk.io/blog/the-essential-api-developer-skills/) — broad role/lifecycle inventory, including testing, operations, communication, and tooling; vendor/tool lists are not design requirements.
- [MuchSkills API developer skills](https://www.muchskills.com/roles/skills-for-api-developer) — breadth inventory rather than normative technical guidance.

The primary links above keep the skill usable when installed outside this repository.

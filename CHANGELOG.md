# Changelog

All notable changes are listed here. Format follows
[Keep a Changelog](https://keepachangelog.com/); versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Add the `software-testing` skill for risk-based test selection, focused test writing, safe execution, flaky-test diagnosis, and honest verification reporting.
- Expand `software-testing` research references across software test lifecycle activities, specialized quality areas, contract and mutation testing, accessibility, security, and reliability.
- Add the `codebase-naming` skill for files, folders, and code identifiers
  across FastAPI, Django/DRF, Node/NestJS, React, Next.js, React Native/Expo,
  Vue/Nuxt, SvelteKit, Go, Spring Boot, and .NET projects, with framework
  references and a naming validator script.
- Add the `api-design` skill for consumer-centered API contract design across HTTP, RPC, GraphQL, and event-driven interfaces, with deeper guidance for retries, concurrency, async operations, multi-tenancy, observability, compatibility, and rollout.
- Add collection-wide skill quality principles and a contributor review checklist.
- Repository scaffold, CI validator, issue and pull request templates.
- Draft `database-naming` skill covering DynamoDB, MySQL, MongoDB, PostgreSQL,
  Redis, and Apache Kafka naming conventions.
- Draft `clean-code` skill for writing, reviewing, and behavior-preserving
  refactoring with context-sensitive guidance.
- Expand `clean-code` with an on-demand review checklist covering design,
  behavior, complexity, tests, and security-sensitive paths; bump its version
  to `0.2.0`.

### Changed

- Rewrite the descriptions of `api-design`, `clean-code`, `codebase-naming`, and
  `software-testing` so the skills load more reliably for short or informal requests.
- `api-design` `0.3.0`: add guidance on idempotency records, 64-bit integers in JSON,
  pagination, webhook signing, GraphQL status codes, and the HTTP QUERY method.
- `clean-code` `0.3.0`: add a reference on rewrites that look equivalent but change
  behavior, and checks for references the compiler cannot see.
- `codebase-naming` `0.2.0`: warn about renames that change an API, table, or route;
  correct the framework references; and rework the validator to report `PASS`,
  `WARN`, or `FAIL`.
- `database-naming` `0.2.0`: add rename guidance for each platform, correct the platform
  references, and extend the validator with platform limits, reserved words, and
  name collisions.
- `software-testing` `0.2.0`: add a reference on test runner traps, a procedure for
  proving that a new test can fail, and guidance on confirming flaky-test fixes.

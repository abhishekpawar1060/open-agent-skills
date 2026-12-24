---
name: software-testing
description: Choose, write, run, and review software tests for code changes. Use when asked to test a feature or bug fix, add regression coverage, review a test suite, diagnose a failing or flaky test, or decide which checks are appropriate across unit, integration, API, UI, end-to-end, property-based, and other software testing approaches.
license: MIT
metadata:
  version: "0.1.0"
---

# Software Testing

Use tests to reduce a specific risk in the software. Follow the repository's existing test tools and conventions, test observable behavior at the smallest useful boundary, and report exactly what was run and what it establishes.

## Workflow

1. **Understand the change and the test request.** Read repository guidance, the relevant implementation, nearby tests, and the current diff when applicable. Identify the user-visible or caller-visible behavior, important boundaries, compatibility constraints, and risks. Do not infer requirements from the implementation alone when a specification or issue exists.
2. **Discover the local test system.** Find test files, project scripts, build targets, CI workflows, fixtures, and supported environments. Check documented commands and tool versions before invoking them. Reuse the project's framework and naming, data, and assertion conventions. Do not install a new framework or create a parallel test structure without a concrete need.
3. **Select coverage by risk.** List the behaviors that could fail and choose the cheapest reliable check that can expose each important failure. Prefer focused unit or component tests for isolated logic; integration or contract tests for real boundaries; and a small number of end-to-end tests for critical user journeys or wiring that lower layers cannot establish. Add relevant non-functional checks only when the change or risk warrants them. There is no universal test ratio or required number of tests.
4. **Write tests for behavior.** Exercise public interfaces and stable outcomes. Cover normal behavior, meaningful boundary cases, invalid input, failure handling, state changes, permissions, and time or concurrency behavior when those are part of the contract. For a bug fix, reproduce the defect with a regression test where practical. Keep each test focused, independent, and diagnosable; avoid asserting incidental implementation details or duplicating the same guarantee at several layers without added value.
5. **Run checks in increasing cost.** Start with the narrowest relevant test or static check, then run broader affected suites and repository-required checks as warranted. Use the project's documented commands. Inspect commands and test setup for external services, credentials, data deletion, network access, paid resources, or production targets before running them; use isolated test resources. Do not point tests at production or trigger consequential external effects without explicit authorization.
6. **Investigate failures.** Read the complete failure and relevant logs. Decide whether it reflects a product defect, a test defect, an environment/setup issue, or an existing failure. Reproduce flaky behavior with isolated and repeated runs when useful, then inspect ordering, shared state, timing, randomness, concurrency, and external dependencies. Do not hide a failure with retries, broad skips, weakened assertions, or a changed expectation unless the cause and intended behavior justify that change.
7. **Review the evidence and report.** Check that new tests fail for the intended reason when practical and pass after the fix. Review for meaningful assertions, independence, cleanup, and accidental coupling. Report commands and outcomes, failures or skips, and any remaining risk. Distinguish tests added from tests executed; never claim coverage, compatibility, or runtime behavior that the checks did not establish.

## Decision guidance

- Treat test levels as boundaries, not a mandatory pyramid quota. Prefer the level that proves the needed contract with acceptable fidelity, speed, and diagnostic value.
- Use a mock or stub to control an external or nondeterministic boundary, not to imitate the code under test. Use a real dependency in a controlled environment when the integration itself is the risk.
- Use table-driven or parameterized tests for a meaningful set of cases. Consider property-based testing for broad input spaces and invariants such as round trips, conservation, or equivalence. Use fuzzing when malformed or adversarial inputs can reach a parser or public boundary. These techniques complement example-based tests.
- Add API or schema contract checks when compatibility between independently changed producers and consumers is at risk. Add browser or device coverage only for supported user environments and changed behavior; avoid testing third-party sites as though they were controlled dependencies.
- Consider performance, load, accessibility, security, migration, resilience, or visual checks when a change affects those quality attributes. Select a bounded check tied to a requirement or credible risk; a passing functional suite does not establish these qualities.
- Coverage percentages show which code executed, not whether assertions would catch a defect. Use coverage to find unexercised areas, then inspect whether tests prove important behavior. Mutation testing can provide stronger evidence when available and proportionate; do not modify production code just to perform an ad hoc mutation check.
- For snapshot or golden-file tests, inspect the semantic change before updating expected output. A generated diff is evidence to review, not automatic approval.
- For test-only requests, avoid changing product code unless the user asks or a failing test demonstrates a necessary defect. For implementation requests, tests should support the requested change without turning the task into an unrelated suite rewrite.

## Load guidance when useful

- Read [test selection and coverage](references/test-selection.md) when choosing test levels, techniques, or quality checks.
- Read [reliable tests and failure diagnosis](references/reliable-tests.md) when dealing with isolation, flaky tests, test doubles, or failure classification.
- Read [the wider testing landscape](references/testing-landscape.md) for lifecycle, static checks, release validation, and specialized quality areas.
- Read [sources and framework documentation](references/sources.md) when a tool-specific command or current testing standard matters.

# Test Selection and Coverage

Choose tests from behavior and risk. A test is useful when it makes a plausible defect observable with a clear failure signal and reasonable execution and maintenance cost.

## Start from behavior

For each changed behavior, identify:

- the entry point and its consumers;
- input classes, boundaries, and invalid values;
- state transitions and side effects;
- dependency or protocol boundaries;
- permissions and trust boundaries;
- timing, retries, ordering, concurrency, or persistence guarantees;
- backward compatibility and failure behavior.

Use requirements, bug reports, API contracts, user journeys, and existing behavior as evidence. Separate stated guarantees from assumptions. Include only cases that exercise distinct risks; do not produce a fixed happy-path/error-path quota.

## Pick the test boundary

| Check | Best fit | What it does not establish |
| --- | --- | --- |
| Unit or component | A focused rule, transformation, state transition, validation, or component behavior | Correct wiring to real dependencies or a complete user journey |
| Integration | Two or more components, storage, queues, filesystem, framework wiring, or a service boundary | Every user journey or every production deployment condition |
| Contract or schema | A provider/consumer interface, serialization, compatibility, or generated contract | Runtime availability or all business behavior |
| End-to-end or UI | A small number of critical journeys through a public entry point | Fast localization of every defect or exhaustive input coverage |
| Manual or exploratory | Usability, visual judgment, device-specific behavior, or an unmodeled scenario | Repeatable regression protection unless converted into an automated check |
| Static analysis or review | Defects detectable in source, schemas, configuration, dependencies, or design artifacts without running the application | Runtime behavior or integration correctness |

Use the lowest layer that can faithfully expose the risk. Move upward only when the concern is the integration or complete journey itself. Avoid adding a slow end-to-end test when a reliable focused test proves the same contract; avoid replacing a real integration check with mocks when wiring is the concern.

## Match techniques to risks

- **Examples and boundary cases:** Test representative values, limits, empty and singleton collections, invalid formats, and transitions around thresholds.
- **Regression tests:** Reproduce the reported failure through the relevant public boundary, assert the corrected outcome, and ensure the test fails against the old behavior when practical.
- **Property-based tests:** State invariants that should hold for generated inputs, such as round-trip encoding, monotonicity, conservation, or equivalence to a simple reference implementation.
- **Fuzz tests:** Feed malformed or adversarial inputs to parsers, decoders, and other exposed input handlers; make crashes, hangs, resource blowups, or unsafe behavior observable.
- **Contract tests:** Check stable request/response schemas, serialization, protocol semantics, and compatibility expectations at a boundary.
- **Model-based or stateful tests:** Exercise sequences of operations against a state machine or reference model when correctness depends on history, such as workflow engines, protocols, and storage APIs.
- **Concurrency and time tests:** Control clocks, schedulers, or synchronization points where possible. Test ordering, cancellation, duplicate work, and race-sensitive invariants without relying on arbitrary sleeps.
- **Performance and load tests:** Measure a stated budget or compare a relevant baseline with controlled inputs and environment. A microbenchmark alone does not establish production capacity.
- **Security tests:** Test concrete trust boundaries and authorization rules, including unauthenticated, unauthorized, cross-tenant, and malformed-input cases when applicable. A functional test suite is not a security audit.
- **Accessibility and visual tests:** Assert semantic and keyboard-accessible behavior where supported. Use visual snapshots only with controlled rendering conditions and review diffs before accepting them.
- **Migration and recovery tests:** Verify upgrade paths, data preservation, rollback or recovery behavior, and compatibility using disposable fixtures or isolated environments.
- **Chaos and fault-injection tests:** Deliberately introduce controlled dependency or infrastructure failures when resilience is a stated concern. Define limits and stop conditions before execution.
- **Visual regression tests:** Compare rendered output under controlled conditions when appearance is part of the contract; manually inspect meaningful diffs to avoid normalizing defects.

## Review coverage claims

Map important requirements and risks to tests and checks. Coverage tools can reveal lines or branches that were not executed, but execution alone does not prove the expected result was asserted. Look for assertions tied to externally meaningful outcomes and test cases that would fail if the target behavior regressed. If mutation testing is already supported, use its results to find weak assertions; mutation scores are signals, not release guarantees.

If an important risk has no practical automated check, say what was not proven and identify a suitable manual, staging, monitoring, or design-level mitigation. Keep the explanation proportionate to the change.

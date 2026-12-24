# Reliable Tests and Failure Diagnosis

Reliable tests give the same meaningful result when run alone, in a different order, and alongside other tests under the supported environment.

## Isolation and dependencies

- Give tests controlled inputs and owned data. Create unique records or namespaces and clean them up even on failure.
- Avoid dependence on test order, shared mutable state, ambient locale/timezone, machine-specific paths, or developer credentials.
- Prefer injected clocks, deterministic seeds, local fakes, or controlled service responses for nondeterministic behavior. Preserve a way to test the real integration separately when it matters.
- Mock at boundaries that are expensive, unavailable, nondeterministic, or unsafe. Keep mocks behaviorally simple and verify externally observable results rather than call choreography unless the interaction itself is the contract.
- Do not mock the behavior being tested or reproduce the production implementation in a test helper.
- Avoid arbitrary sleeps. Wait on observable conditions, use framework synchronization, or control time directly.
- Keep tests independent so parallel execution is safe. If a shared resource prevents parallelism, isolate it or make the narrow constraint explicit.

## Diagnose a failing test

1. Capture the exact command, environment, test name, failure, and relevant logs.
2. Run the smallest failing case alone. Compare with the full-suite result to detect order or shared-state dependence.
3. Inspect setup, cleanup, fixtures, clock/randomness, concurrency, external services, and resource limits.
4. Decide whether the expected behavior, product implementation, test assertion, or environment is wrong using the contract and observable evidence.
5. Fix the root cause, then rerun the failing case and the affected broader suite.

Classify the outcome plainly:

- **Product failure:** The implementation violates an established requirement or contract.
- **Test failure:** The test is asserting an unintended detail, has invalid setup, or is nondeterministic.
- **Environment failure:** Required tooling, service, configuration, or resource is missing or unhealthy.
- **Pre-existing failure:** The same issue is demonstrably present outside the current change or before it, where that comparison is available.
- **Inconclusive:** Evidence does not support a reliable classification.

Retries can help gather evidence about intermittency, but a green retry does not erase the first failure. Do not increase retries or timeouts as a substitute for understanding the cause. Preserve logs, traces, or seeds needed to reproduce the issue without exposing secrets or personal data.

## Safe execution

Before running a test command, inspect its scripts and configuration if its effects are unclear. Confirm whether it can write to shared locations, reset databases, call paid APIs, send messages, access production, or use real credentials. Use disposable services and data when available. Ask for authorization when a test requires consequential external effects or an environment the user has not authorized.

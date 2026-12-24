# The Wider Testing Landscape

Software testing includes more than writing unit tests. Choose activities from the product risk, lifecycle stage, and available evidence. These categories overlap: a regression check can be unit, integration, or end-to-end; security and performance are quality concerns that can be examined at several levels.

## Lifecycle activities

- **Static checks and reviews:** Inspect code and artifacts without executing the system. Examples include compiler/type checks, linting, schema validation, static analysis, dependency and secret scanning, code review, and review of requirements or migrations. These catch different defect classes and do not prove runtime behavior.
- **Component and integration testing:** Exercise isolated logic and interactions among components or services. Use realistic dependencies where interaction fidelity is the risk, and controlled doubles where isolation or reproducibility matters.
- **System and acceptance testing:** Check system behavior against requirements and user or business needs. Automated end-to-end tests should cover a small set of high-value journeys. Exploratory testing can investigate areas where scripted cases are incomplete; record the charter, observations, and reproducible defects when useful.
- **Confirmation and regression testing:** After a defect fix, confirmation testing checks that the reported defect is corrected. Regression testing checks for unintended effects in previously working behavior. A regression test may be at any test level.
- **Release and operational validation:** Smoke checks verify essential behavior after build or deployment. Staged rollout or canary observation can expose risks that isolated pre-release tests cannot. Production checks require explicit safeguards, authorization, observability, and a rollback or stop plan; never treat them as ordinary local tests.
- **Maintenance and migration testing:** For schema, data, dependency, or platform changes, verify upgrade paths, supported compatibility, data integrity, and recovery using disposable or isolated environments.

## Quality areas

- **Functional correctness:** Requirements, business rules, edge cases, errors, and state transitions.
- **Compatibility and interoperability:** API and message contracts, serialization, supported clients, browser and device matrices, and version transitions.
- **Security and privacy:** Authentication, authorization, tenant isolation, input handling, sensitive data exposure, logging, dependency risks, and abuse cases. Scope testing to owned systems and approved environments; focused tests do not replace threat modeling or a security assessment.
- **Performance and capacity:** Latency, throughput, resource use, saturation, and degradation under expected or peak load. State the workload, environment, and threshold; distinguish a repeatable benchmark from an end-to-end load test.
- **Reliability and resilience:** Timeouts, retries, cancellation, duplicate delivery, dependency failure, recovery, failover, and graceful degradation. Inject faults only in controlled environments and observe user-visible or service-level outcomes.
- **Accessibility and usability:** Semantic behavior, keyboard operation, focus, assistive technology, and task completion. Automated checks catch some issues, but human evaluation is required for conformance and actual user experience.
- **Visual and localization quality:** Layout, rendering, right-to-left direction, long or translated strings, dates, currencies, and locale-sensitive behavior. Control browser, fonts, data, and rendering conditions; review visual diffs rather than accepting them blindly.
- **Data quality and correctness:** Constraints, transformations, ordering, duplicate handling, precision, retention, and migration. Use representative synthetic data where possible and avoid copying sensitive production records into test systems.
- **Build, configuration, and deployment:** Build reproducibility, configuration parsing, environment-specific behavior, infrastructure definitions, packaging, and startup/shutdown. Validate the actual artifact or configuration boundary that changed.

## Planning and execution boundaries

For a small code change, a short risk-to-check map is usually enough. For a broad feature, regulated product, major migration, or release decision, use a dedicated test plan that records scope, environments, data, entry and exit criteria, responsibilities, and residual risk. Keep that plan separate from implementation-time test authoring when the project uses a formal lifecycle.

Do not imply that a green CI run proves a product is defect-free. State the commit or artifact, test environment, suites and checks run, relevant skips, and meaningful limitations. For a release decision, include untested risks and operational signals that will be watched after rollout.

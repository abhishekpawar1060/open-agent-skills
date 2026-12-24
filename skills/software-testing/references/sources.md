# Sources and Framework Documentation

Use project-specific documentation and the versions actually installed in the repository. These sources support the general testing guidance; they do not impose a universal test mix or tool choice. Recheck current documentation when commands or behavior may have changed.

## Testing principles and risk

- [ISTQB Foundation Level Syllabus v4.0.1](https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf) — risk analysis informs test scope, levels, types, techniques, effort, and prioritization.
- [Google Testing Blog: Just Say No to More End-to-End Tests](https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html) — focused unit and integration tests can provide faster and more local feedback; the exact mix varies by team.
- [Google Testing Blog: Test Flakiness](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html) — flaky tests undermine trust and should be diagnosed rather than ignored.
- [Software Engineering at Google: Testing Overview](https://abseil.io/resources/swe_at_google.2.pdf) — test doubles, small and large tests, test size, and testing culture.
- [Playwright testing best practices](https://playwright.dev/docs/best-practices) — user-visible behavior, isolation, controlled dependencies, and resilient assertions for browser tests.
- [Testing Library guiding principles](https://testing-library.com/docs/guiding-principles/) — tests should resemble how software is used.
- [Pact introduction](https://docs.pact.io/) — consumer/provider contract tests and their boundary relative to functional testing.
- [Stryker mutation testing](https://stryker-mutator.io/docs/) — mutation testing changes code to assess whether tests detect behavioral changes.

## Technique and tool references

- [pytest documentation](https://docs.pytest.org/en/stable/) — Python test discovery, fixtures, parametrization, and execution.
- [Hypothesis](https://hypothesis.readthedocs.io/en/latest/) — property-based tests and generated edge cases for Python.
- [Playwright documentation](https://playwright.dev/docs/intro) — browser test authoring, isolation, execution, and debugging.
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/) — web application security testing scenarios and techniques.
- [Google SRE Workbook: Testing for Reliability](https://sre.google/workbook/testing-reliability/) — reliability-focused testing considerations.
- [W3C: Evaluating Web Accessibility](https://www.w3.org/WAI/test-evaluate/) — accessibility evaluation methods and the need for knowledgeable human evaluation.
- [Playwright running and debugging tests](https://playwright.dev/docs/running-tests) — filtering, execution, and debugging browser tests.

## Related agent skill research

Comparable public skills reviewed during initial design included [agent-test-kit](https://github.com/rahul-bhave/agent-test-kit), which explicitly focuses on agent systems and excludes general software testing; [Codagent's test-plan skill](https://github.com/codagent-ai/agent-skills/blob/main/skills/test-plan/SKILL.md), which focuses on planning integration, end-to-end, and acceptance obligations rather than implementing and running tests; and [realdreamer's TypeScript testing skill](https://github.com/realdreamer/agent-skills), which provides language-specific unit-test and review guidance. This skill stays general across software and focuses on the practical testing loop for a change.

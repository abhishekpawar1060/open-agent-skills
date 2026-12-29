# Clean Code: principles and sources

This is a short rationale and source index for the skill. Apply these ideas as design guidance, in the context of the target language and repository.

## Core principles

### Readability belongs to the team and codebase

Consistent conventions reduce the effort needed to read unfamiliar code and make formatting automation possible. A universal style guide cannot replace the repository's own choices: use its formatter, lint rules, established idioms, and naming patterns. Microsoft explicitly frames its C# conventions as choices teams may adopt or modify, and notes that conventions support readability, collaboration, and maintenance.

### Refactoring preserves observable behavior

Fowler defines refactoring as changing internal structure to make code easier to understand and modify without changing observable behavior. Small behavior-preserving transformations keep the scope reviewable. A code smell is a signal to investigate rather than a diagnosis: context determines whether a long method or data-only type is actually a problem.

When a task includes a feature or bug fix, distinguish that behavior change from structural cleanup where practical. Keep each change easy to review and verify against relevant tests or checks.

### Design heuristics need judgment

Names should help readers infer purpose; functions should have a coherent responsibility; comments should preserve knowledge the code does not express well. These do not imply universal limits such as a maximum function length or parameter count. Nor do they require exceptions, non-null values, object-oriented abstractions, or test-first development in every language and codebase. Follow the project's error model, language guidance, and actual task constraints.

### Error handling and security are part of maintainability

An error path that silently loses failures, leaks sensitive details, or leaves resources inconsistent is hard to maintain and can be unsafe. Handle errors at a layer that has enough context to respond; preserve useful diagnostics for operators while keeping sensitive details out of user-facing output. Follow framework and project conventions for resource cleanup, validation, logging, and failure propagation. This skill is not a substitute for a dedicated security review.

## Sources

- Martin Fowler, [Refactoring](https://refactoring.com/index.html): definition and behavior-preserving steps.
- Martin Fowler, [Code Smell](https://martinfowler.com/bliki/CodeSmell.html): smells are indicators to investigate, not automatic defects.
- Google, [C++ Style Guide](https://google.github.io/styleguide/cppguide.html): consistency, readability, and project conventions.
- Google, [Go Style Guide](https://google.github.io/styleguide/go/guide): clarity, simplicity, maintainability, context-sensitive naming and no fixed line-length target.
- Google Engineering Practices, [What to look for in a code review](https://github.com/google/eng-practices/blob/master/review/reviewer/looking-for.md): design, functionality, complexity, tests, naming, comments, and style. This document is in an archived repository.
- Microsoft Learn, [.NET coding conventions](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions): team conventions, analyzers, readability, and security.
- OWASP Developer Guide, [Handle All Errors and Exceptions](https://devguide.owasp.org/en/04-design/02-web-app-checklist/10-handle-errors-exceptions/): reliable and secure error handling.
- OWASP, [Secure Code Review Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html): threat-aware review at changed trust boundaries and a distinction between baseline and diff-based reviews.
- Studies of coding agents on refactoring tasks: [arXiv 2605.08366](https://arxiv.org/html/2605.08366) (incomplete migrations), [arXiv 2608.00924](https://arxiv.org/abs/2608.00924) (behavior and hidden references), [arXiv 2601.21276](https://arxiv.org/abs/2601.21276) (missed reuse), and [arXiv 2603.04177](https://arxiv.org/abs/2603.04177) (open-ended requests).
- Astral, [Ruff linter: fix safety](https://docs.astral.sh/ruff/linter/#fix-safety): safe versus unsafe automatic fixes.

## User-provided references

The two supplied `SKILL.md` drafts contributed the topics of intention-revealing names, cohesive functions, useful comments, formatting, error handling, testing, and common smells. Their rigid thresholds and universal prescriptions were not carried forward because they conflict with context-sensitive language and repository practices.

The practical synthesis is to inspect context and ownership first, make the smallest meaningful change, preserve contracts, and report verifiable findings. Google’s review guidance reinforces that review spans design, functionality, complexity, tests, naming, comments, and style; its Go guidance prioritizes clarity and simplicity and explicitly rejects a one-size-fits-all line-length rule. OWASP treats secure review as focused work informed by architecture, trust boundaries, and risk. Those are reasons to route security-sensitive changes to targeted review, rather than marking every clean-code task as a security audit. Do not treat popularity, stars, or claims such as "production-grade" as evidence that a rule is correct.

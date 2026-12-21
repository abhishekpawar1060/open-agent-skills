---
name: clean-code
description: Write, refactor, or review code for readability and maintainability. Use when a user asks to clean up code, improve code quality, refactor for clarity, apply clean-code principles, or review code for maintainability.
license: MIT
metadata:
  version: "0.2.0"
---

# Clean Code

Make code easier for the next maintainer to understand and safely change. Keep behavior and public contracts intact unless the user asks to change them. Clean code is a context-sensitive design goal, not a fixed set of line-count or syntax rules.

## Workflow

1. **Learn the local context.** Read the relevant code, nearby tests, project guidance, and formatting or lint configuration. Locate the existing architectural boundary or module responsible for this behavior. Follow established conventions unless the user asks to change them or they conflict with correctness.
2. **Understand the contract.** Identify observable behavior, callers, data and error contracts, and relevant edge cases before changing structure. For new code, clarify intended behavior from the request and surrounding code.
3. **Choose a focused improvement.** Prefer the smallest change that makes intent clearer or reduces meaningful duplication or coupling. Avoid unrelated cleanup and speculative abstractions.
4. **Make intent visible.** Use names that reflect domain meaning and actual types. Keep functions and modules cohesive; place behavior with the code that owns its responsibility, and separate work only when doing so clarifies responsibility or creates a useful boundary. Keep control flow straightforward and side effects visible.
5. **Preserve useful context.** Replace comments that merely restate code when clearer code is practical. Keep or add comments for rationale, constraints, non-obvious behavior, security implications, or external requirements that code alone cannot explain.
6. **Verify proportionally.** For behavior-preserving refactors, use relevant existing tests or checks when available and within task scope. For behavior changes, verify the requested behavior. If verification cannot be run, say what remains unverified. Do not claim tests passed unless they were run.
7. **Report clearly.** Summarize the concrete cleanup, any contract or behavior change, and verification performed or blocked.

## Design guidance

- Prefer specific, searchable names over vague names, misleading abbreviations, or type suffixes that add no meaning. Match the language's naming style.
- Keep each function focused on one coherent operation. Split a long function only when the extracted unit has a clear purpose and a useful name; shortness alone is not the goal.
- Make dependencies, mutation, I/O, and failure paths apparent. Keep error handling near the boundary where an error can be meaningfully handled. Use the project's established result, exception, nullability, and validation conventions.
- Remove duplication when it represents the same knowledge or policy. Similar-looking code may be clearer when kept separate if it represents different rules or likely changes independently.
- Prefer simple, direct control flow. Avoid premature generalization, unnecessary indirection, and abstractions that make the common path harder to follow.
- Keep formatting consistent with the repository and use its formatter or analyzer where available. Formatting conventions are not a substitute for understandable structure.
- Treat code smells as prompts to investigate, not proof of a defect. A long method, data-only type, repeated expression, or multiple arguments may be justified by the domain or local design.
- Respect the architecture that exists. Do not introduce layers, patterns, folders, or generic frameworks just to satisfy a clean-code or clean-architecture slogan. If code placement is unclear, inspect nearby modules and dependency direction before moving or duplicating it.
- Preserve necessary API compatibility, serialization shape, ordering, timing, concurrency behavior, and security properties during refactoring. If the desired cleanup would change an observable contract, call that out and obtain direction when the request does not already authorize it.

## Review feedback

When asked to review, lead with actionable findings, ordered by impact. For each finding, identify the location, explain the concrete maintenance or correctness consequence, and suggest a proportionate fix. Separate confirmed issues from questions or optional improvements. Do not report personal style preferences as defects when the code follows local conventions.

## Further reading

Read [references/review-checklist.md](references/review-checklist.md) when doing a broad code review or cleanup pass. Read [references/principles-and-sources.md](references/principles-and-sources.md) for source links and the reasoning behind these guidelines.

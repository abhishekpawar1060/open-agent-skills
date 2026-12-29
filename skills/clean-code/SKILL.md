---
name: clean-code
description: Behavior-preserving refactoring and maintainability review. Use this skill before editing or answering whenever someone wants existing code tidied, simplified, flattened, renamed for clarity, split up, deduplicated, or reviewed for readability, even for one pasted function or a casual ask like "nobody wants to touch this", "should I extract a base class", "this class is too big", or "look this over before I merge". Covers finding the behavior a cleanup can silently change (null handling, ordering, rounding, exceptions, side effects), deciding when similar code should stay separate, and reporting findings by impact. Not for debugging runtime errors, performance tuning, or writing tests.
license: MIT
metadata:
  version: "0.3.0"
---

# Clean Code

Make code easier for the next maintainer to understand and safely change. Keep behavior and public contracts intact unless the user asks to change them. Clean code is a context-sensitive design goal, not a fixed set of line-count or syntax rules.

## Workflow

1. **Learn the local context.** Read the relevant code, nearby tests, project guidance, and formatting or lint configuration. Locate the existing architectural boundary or module responsible for this behavior. Follow established conventions unless the user asks to change them or they conflict with correctness.
2. **Understand the contract.** Identify observable behavior, callers, data and error contracts, and relevant edge cases before changing structure. For new code, clarify intended behavior from the request and surrounding code.
3. **Choose a focused improvement.** Prefer the smallest change that makes intent clearer or reduces meaningful duplication or coupling. Avoid unrelated cleanup and speculative abstractions. Small means narrow in purpose, not half-finished: when you replace something, list every call site first (search by symbol and by string), migrate all of them, then delete the superseded code with its now-unused helpers, state, imports, and flags. Keep the old path only if external callers need it, and say so. Before finishing, search for the old name and account for every remaining hit; passing tests does not show the migration is complete.
   - If the request names an area but not a change, list the two or three candidate refactorings with the cost each removes, then implement the best-supported one. Ask first only when the candidates touch public contracts or many files; otherwise proceed and mention the ones you left.
4. **Make intent visible.** Use names that reflect domain meaning and actual types. Keep functions and modules cohesive; place behavior with the code that owns its responsibility, and separate work only when doing so clarifies responsibility or creates a useful boundary. Keep control flow straightforward and side effects visible.
5. **Preserve useful context.** Replace comments that merely restate code when clearer code is practical. Keep or add comments for rationale, constraints, non-obvious behavior, security implications, or external requirements that code alone cannot explain.
6. **Verify proportionally.** Run the relevant checks before editing to know the baseline, and again after. Before applying a simplification that looks equivalent, check it against [references/behavior-traps.md](references/behavior-traps.md). If the code has no tests and the change is more than a rename or local extraction, first capture current outputs for representative and edge inputs, including existing quirks, in a small characterization test or throwaway script. In a behavior-preserving refactor, do not change an assertion or expected value to get to green: that is a contract change, so report it. Test edits limited to imports, renamed symbols, and mock targets are fine, but confirm that a moved mock target still intercepts the call. For behavior changes, verify the requested behavior. If verification cannot be run, say what remains unverified. Do not claim tests passed unless they were run.
7. **Report clearly.** Summarize the concrete cleanup, any contract or behavior change, and verification performed or blocked.

## Design guidance

- Prefer specific, searchable names over vague names, misleading abbreviations, or type suffixes that add no meaning. Match the language's naming style.
- Before renaming or deleting, check references the compiler cannot see: reflection and string-built handler names, dependency injection and plugin registration, routes, templates, config and environment keys, serialized or ORM field names, mock paths, and exported symbols used by other packages. Python parameter names are public API unless positional-only. If you cannot rule out dynamic use, report the code as possibly dead instead of deleting it.
- Keep each function focused on one coherent operation. Split a long function only when the extracted unit has a clear purpose and a useful name; shortness alone is not the goal.
- Make dependencies, mutation, I/O, and failure paths apparent. Keep error handling near the boundary where an error can be meaningfully handled. Use the project's established result, exception, nullability, and validation conventions.
- Remove duplication when it represents the same knowledge or policy. Similar-looking code may be clearer when kept separate if it represents different rules or likely changes independently. Before adding or extracting a helper, search the repository for one that already does the job, by behavior and by likely names, including shared modules and existing dependencies. Reuse or extend it if the semantics match, and mention near-matches you rejected.
- Prefer simple, direct control flow. Avoid premature generalization, unnecessary indirection, and abstractions that make the common path harder to follow.
- Keep formatting consistent with the repository and use its formatter or analyzer where available. Formatting conventions are not a substitute for understandable structure. Use formatters and safe autofixes only on the files you touch. Do not enable unsafe fixes (for example `ruff check --fix --unsafe-fixes`) in a behavior-preserving cleanup unless you review each hunk as a code change.
- Treat code smells as prompts to investigate, not proof of a defect. A long method, data-only type, repeated expression, or multiple arguments may be justified by the domain or local design.
- Respect the architecture that exists. Do not introduce layers, patterns, folders, or generic frameworks just to satisfy a clean-code or clean-architecture slogan. If code placement is unclear, inspect nearby modules and dependency direction before moving or duplicating it.
- Preserve necessary API compatibility, serialization shape, ordering, timing, concurrency behavior, and security properties during refactoring. If the desired cleanup would change an observable contract, call that out and obtain direction when the request does not already authorize it.

## Review feedback

When asked to review, lead with actionable findings, ordered by impact. For each finding, identify the location, explain the concrete maintenance or correctness consequence, and suggest a proportionate fix. Separate confirmed issues from questions or optional improvements. Do not report personal style preferences as defects when the code follows local conventions.

## Further reading

Read [references/review-checklist.md](references/review-checklist.md) when doing a broad code review or cleanup pass. Read [references/principles-and-sources.md](references/principles-and-sources.md) for source links and the reasoning behind these guidelines.

# Clean Code review checklist

Use this checklist for a broad review or cleanup pass. For a small task, inspect only the areas relevant to the change. A checklist item is a prompt to investigate, not proof of a defect. Report a finding only when you can explain its concrete impact and point to evidence in the code or contract.

## 1. Intent and scope

- What user or system behavior is this code responsible for?
- Is the change solving the requested problem, or adding speculative features and abstractions?
- Does it belong in this module or layer according to the project's existing structure and dependency direction?
- Can the change be kept local enough to understand and review? Is unrelated formatting or cleanup obscuring the functional diff?

## 2. Behavior and contracts

- Does the implementation match the intended behavior for normal and boundary inputs?
- Are preconditions, invariants, state transitions, ordering, and side effects clear?
- Are public APIs, persistence and serialization formats, messages, and compatibility expectations preserved where required?
- Could the change alter timing, retries, idempotency, resource lifetime, concurrency, or transaction behavior?
- Are failure paths meaningful and complete? Can they leave partial state, leak resources, hide an error, or continue after a security-sensitive failure?

## 3. Names and local reasoning

- Do names reflect domain meaning, scope, and actual types? Are abbreviations established and unambiguous?
- Can a reader follow the common path without tracing many distant definitions?
- Are Boolean conditions and compound predicates understandable? Would a named predicate or guard clause make intent clearer?
- Are mutation, I/O, global state, and other side effects visible from the call site and function name?
- Are comments accurate and useful? Prefer rationale, constraints, and non-obvious behavior; remove comments that only repeat the next line when clearer code can replace them.

## 4. Functions, modules, and dependencies

- Does each function or module have a coherent responsibility and a useful level of abstraction?
- Is any unit difficult to understand because it combines unrelated work, deep branching, many hidden assumptions, or too much state?
- Would extracting or moving code give it a clear name, owner, or test seam? Avoid extraction that merely adds indirection.
- Is duplicated logic actually the same rule or knowledge, or does it only look similar? Would deduplication couple concepts that change independently?
- Are dependencies directed toward stable boundaries? Are interfaces, callbacks, configuration objects, or factories buying real flexibility, or only adding ceremony?
- Does the code follow the project's established architecture without introducing extra layers or patterns without a current need?

## 5. Errors, validation, and security-sensitive paths

- Are untrusted inputs validated at the appropriate boundary, including type, range, format, size, and business constraints where relevant?
- Are errors propagated, translated, or handled at a layer that can make a meaningful decision? Avoid swallowing errors or catching failures the code cannot handle.
- Do user-facing errors avoid exposing secrets or internal details while logs retain safe, useful diagnostics?
- Are authorization checks applied to the resource and action, not only to a UI or caller assumption?
- Are data access and command boundaries using safe APIs, such as parameterized queries or safe argument handling, where applicable?
- Are security properties preserved by the cleanup? If the change crosses a trust boundary or touches auth, secrets, parsing, serialization, or data access, review that path specifically. Do not imply that a general clean-code pass is a security audit.

## 6. Tests and verification

- Do tests cover the promised behavior and important edge or failure cases changed here?
- Would a test fail if the relevant behavior were broken, or could it pass without exercising the assertion that matters?
- Are assertions clear and focused? Are tests isolated from order, time, network, or shared state when they need to be repeatable?
- Are tests themselves understandable and proportionate, without duplicating implementation details unnecessarily?
- Which repository checks are relevant and available? Prefer the narrowest useful tests first, then broader checks when warranted by scope.
- If behavior is meant to stay unchanged, compare the relevant outcomes before and after. State clearly when tests or checks could not be run.

## 7. Simplicity, performance, and style

- Is there a simpler expression of the same behavior that remains clear in this language?
- Is complexity necessary for a known requirement, or is it speculative generality, unused configuration, indirection, or duplicated state?
- Is a performance-sensitive path affected? Look for repeated work, unnecessary allocations, blocking I/O, or changed algorithmic behavior when relevant, but do not optimize without a meaningful reason.
- Does formatting follow the repository's formatter and nearby conventions? Keep mechanical formatting separate from behavior changes when it would hide the diff.
- Is a style suggestion supported by project guidance or a concrete readability benefit? Keep subjective preferences non-blocking.

## 8. Findings and outcome

For each review finding, provide:

- **Location:** the specific file and line or small code region.
- **Impact:** the behavior, maintenance cost, or risk that follows from the issue.
- **Evidence:** the relevant branch, caller, contract, or missing case that supports the finding.
- **Action:** a proportionate correction or a focused question when the contract is unclear.

Order confirmed findings by impact. Keep questions and optional improvements separate from defects. If no actionable issue is found, say so without inventing nits. For implementation work, summarize the cleanup, any behavior change, and what verification actually ran.

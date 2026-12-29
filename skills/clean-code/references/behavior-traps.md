# Rewrites that look equivalent but are not

Check this list before applying a "simplification" in a behavior-preserving change. The core case of each row was executed on Node 24.12, Python 3.13, or Java 25. If the "safe when" condition cannot be shown from the code and its callers, keep the original form or report the difference.

## Defaults and empty values

| Rewrite | What changes | Safe when |
| --- | --- | --- |
| JS `a \|\| b` to `a ?? b`, or back | `0`, `''`, `false`, and `NaN` take the default only with `\|\|` | None of those values can occur |
| JS null check to a destructuring default `({ n = 1 })` | The default applies to `undefined` only; `null` stays `null` | `null` is never passed |
| Python `if d is None` to `d or default` | A passed `[]`, `0`, or `''` is replaced, and mutations of a passed empty list are lost | Falsy inputs are meant to get the default |
| Java null check to `getOrDefault` | A key mapped to `null` returns `null`, not the default | The map cannot hold null values |

## Eager, lazy, and evaluation order

| Rewrite | What changes | Safe when |
| --- | --- | --- |
| Python function returning a list to a generator | Validation no longer raises at call time; a second iteration is empty | Every caller iterates once, and no caller depends on early errors |
| Python `any([f(), g()])` to `any(...)` over a generator | Later calls are skipped after the first true value | The calls have no side effects |
| Java `orElseGet(() -> f())` to `orElse(f())` | `f` runs even when a value is present | `f` is cheap and has no side effects |

## Async order and error capture

| Rewrite | What changes | Safe when |
| --- | --- | --- |
| JS `return await p` to `return p` inside `try` | A rejection escapes the local `catch` | The call is outside any `try` |
| JS sequential `await` loop to `Promise.all(items.map(...))` | All calls start at once; order, rate, and partial progress on failure change | Calls are independent and the target tolerates the concurrency |
| JS loop to `forEach(async ...)` | The caller continues before the work finishes, and rejections are unhandled | Avoid it |
| Moving a call into an existing `try` | The handler now also hides errors from that call (an internal `KeyError` becomes "missing") | The moved call cannot raise the caught type |

## Collections, equality, and types

| Rewrite | What changes | Safe when |
| --- | --- | --- |
| Java `collect(Collectors.toList())` to `.toList()` | The result rejects `add`, `sort`, and `remove` | No caller mutates it |
| Java `Stream.of(...).toList()` to `List.of(...)` | A null element throws `NullPointerException` | Elements are never null |
| JS `Map` to a plain object | Integer-like keys are enumerated first, in numeric order | Order does not matter or keys are never integer-like |
| Python class to `@dataclass` | `==` compares values, and instances become unhashable | Instances are not set members or dict keys, and nothing relies on identity |
| JS `map(x => parseInt(x))` to `map(parseInt)` | The index is passed as the radix: `['10','10','10']` gives `[10, NaN, 2]` | The function takes exactly one argument |

## Sources

- [Java `Stream.toList`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/Stream.html): the returned list is unmodifiable and allows nulls.
- [Ruff: fix safety](https://docs.astral.sh/ruff/linter/#fix-safety): unsafe fixes can change runtime behavior or remove comments.

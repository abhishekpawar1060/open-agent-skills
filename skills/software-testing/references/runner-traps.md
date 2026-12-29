# Runner traps: green results that prove nothing

Use this when a pass matters as evidence. Behavior depends on the version, so check the installed one.

## Zero tests matched

| Runner | A filter that matches nothing | How to notice |
| --- | --- | --- |
| `go test -run X` | Exits 0 | `[no tests to run]` |
| `cargo test X` | Exits 0 | `0 passed; N filtered out` |
| `node --test --test-name-pattern=X` | Exits 0 and can report the file itself as 1 pass | The test name is missing from the output |
| `dotnet test --filter X` (VSTest) | Exits 0 unless `TreatNoTestsAsError` is true | Total count |
| Microsoft.Testing.Platform | Exits 8 for a module with no tests, but one empty module does not fail a multi-module run | Per-module counts |
| pytest; `unittest` (3.12+) | Exits 5 | `no tests ran` |
| Maven Surefire `-Dtest=X` | Fails by default (`failIfNoSpecifiedTests`) | Build error |

Treat `passWithNoTests` in a Jest or Vitest configuration as a warning sign.

## Reruns that did not run

`go test ./...` replays cached passes and prints `(cached)`. A change in an external database or service does not invalidate the cache. Use `-count=1`. Look for the equivalent marker in any build tool with a task or remote cache.

## Async tests that pass without testing

- `async def` tests in a plain `unittest.TestCase` pass without running the body. Use `IsolatedAsyncioTestCase`.
- Without an async plugin, pytest before 8.4 skips async tests; 8.4 and later fail them.
- In Jest and Vitest, `await` or return every `.resolves` and `.rejects` assertion. Otherwise the test ends first.
- In Playwright, write `await expect(locator).toBeVisible()`. `expect(await locator.isVisible()).toBe(true)` checks once and does not retry.

## First-run snapshots

- Jest and Vitest write a missing snapshot on a local run and pass. Inspect the file, commit it, then rerun in CI mode (`jest --ci`, `CI=1 vitest run`), where missing snapshots are not written.
- Playwright reports a missing baseline on the first run but still writes the image, so the second run passes. Inspect that image too. File names include browser and platform, so generate baselines on the platform CI uses.

## Repeat and shuffle

- Go: `go test -run X -count=300 -race -shuffle=on`; the seed is printed.
- Playwright: `--repeat-each=N --retries=0`. A test that passes on retry is "flaky" and the run still exits 0 unless `--fail-on-flaky-tests` is set.
- Jest: `--randomize`. Vitest: `--sequence.shuffle.tests`. pytest: the pytest-randomly plugin, if the project has it, with the printed seed.

## Sources

- [pytest exit codes](https://docs.pytest.org/en/stable/reference/exit-codes.html) and [changelog](https://docs.pytest.org/en/stable/changelog.html)
- [Go command: test caching and flags](https://pkg.go.dev/cmd/go)
- [Playwright command line](https://playwright.dev/docs/test-cli)
- [Jest snapshot testing](https://jestjs.io/docs/snapshot-testing)

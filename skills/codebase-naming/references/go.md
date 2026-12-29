# Go naming conventions

Use this reference when naming or reviewing Go repositories, packages, files,
exported/unexported identifiers, interfaces, initialisms, getters/setters, and
tests.

## Hard rules vs. team conventions

- **Compiler-enforced Go rules:**
  - Visibility is controlled purely by case: identifiers starting with an
    uppercase letter are **exported** (`User`, `NewClient`); lowercase
    identifiers are **package-private** (`user`, `parseToken`).
  - Directories named `internal/` are enforced by the `go` toolchain—packages
    under `internal/` can only be imported by packages rooted at the parent of
    `internal/`.
  - Files ending in `_test.go` are compiled only during `go test`.
  - Files with OS/arch suffixes (`_linux.go`, `_windows_amd64.go`) are build
    constraints recognized by `go build`.
  - Never end a non-platform filename in a GOOS/GOARCH word (`js`, `ios`,
    `android`, `windows`, `arm`, `wasm`, ...), with or without `_test`.
    `report_js.go` builds only for `GOOS=js`; elsewhere the symptom is
    `undefined: X`. Reorder it (`js_report.go`) or rename it.
  - `_unix.go` is **not** an implicit constraint. `unix` works only as a tag, so
    `signal_unix.go` must also carry `//go:build unix`; without it the file
    compiles on Windows too.
- **Idiomatic Go conventions (Effective Go & Google Go Style Guide):** Short
  single-word lowercase packages, initialism casing, no `Get` prefix on getters,
  `-er` interfaces, and avoiding package-name stutter.

## Directories and files

| Artifact | Rule / convention | Examples | Avoid |
| --- | --- | --- | --- |
| Package directory | Short, lowercase, single word; **no underscores, hyphens, or `camelCase`** | `user/`, `billing/`, `httputil/` | `user_service/`, `user-service/`, `userService/` |
| Binary entrypoint directory | `cmd/<binary-name>/main.go` | `cmd/api/main.go`, `cmd/worker/main.go` | Putting multiple `main.go` files in repo root |
| Private application/library packages | `internal/<package>/` | `internal/auth/`, `internal/orders/` | Exposing internal-only packages at top level |
| Source file (`.go`) | Lowercase `snake_case.go` (or single lowercase word) | `server.go`, `token_validator.go`, `order_handler.go` | `TokenValidator.go`, `token-validator.go` |
| Platform-specific source file | `<name>_<goos>.go` or `<name>_<goos>_<goarch>.go` | `signal_linux.go`, `paths_windows.go`, `asm_linux_arm64.go` | Ad-hoc platform names like `windowsPaths.go` |
| Test file | `<target>_test.go` | `token_validator_test.go` | `token_validator.spec.go` |
| Test package (black-box) | `package <pkg>_test` | `package auth_test` | Using `_test` suffix for non-test packages |

Note: `pkg/` is optional in Go repositories—do not create `pkg/` unless the
repository already uses it or explicitly publishes reusable public packages
alongside `internal/`.

## Identifiers, initialisms, and interfaces

| Identifier | Go idiom | Examples | Avoid |
| --- | --- | --- | --- |
| Exported type / func / const | `PascalCase` (`MixedCaps`) | `OrderService`, `NewClient`, `DefaultTimeout` | `order_service`, `DEFAULT_TIMEOUT` (`SCREAMING_SNAKE_CASE` is non-idiomatic in Go) |
| Unexported var / func / field | `camelCase` (`mixedCaps`) | `maxRetries`, `parseHeader`, `retryDelay` | `max_retries`, `_internal` |
| Initialisms & acronyms | Uniform case (`ID`, `URL`, `HTTP`, `JSON`, `API`, `DB`) | `userID`, `UserID`, `HTTPClient`, `httpClient`, `xmlParser` | `userId`, `UserId`, `HttpClient`, `ApiUrl` |
| Single-method interface | `<Verb>er` (noun from method name) | `Reader`, `Validator`, `OrderSaver` | `IReader`, `OrderValidatorInterface` |
| Multi-method interface | Noun or capability name (no `I` prefix) | `OrderStore`, `TokenVerifier` | `IOrderStore` |
| Getter method | Field name without `Get` prefix | `func (u *User) Email() string` | `GetEmail()` |
| Setter method | `Set<Field>` | `func (u *User) SetEmail(email string)` | `UpdateEmailField()` |
| Constructor function | `New(...)` (if package has one primary type) or `New<Type>(...)` | `user.New()`, `auth.NewTokenVerifier()` | `user.NewUser()` (stutters!) |
| Error variable / type | Sentinel var `Err<Reason>`; custom type `<Reason>Error` | `var ErrNotFound = errors.New(...)`, `type ValidationError struct` | `NotFoundErr` var, `ValidationException` |
| Receiver name | 1–2 lowercase letters matching the type; omit name if unused (never `_`, `this`, or `self`) | `func (s *Server) Start()`, `func (Client) Do()` | `func (self *Server) Start()`, `func (_ *Server) Ping()`, mixing `s` and `srv` on same type |
| Test / Benchmark / Example funcs | `Test<Func>[_<Case>]`, `Benchmark<Func>`, `Example<Func>` (underscores allowed) | `TestParseToken_Expired`, `BenchmarkHash` | `testParseToken` (ignored by `go test`) |

## Anti-stutter and package hygiene

- **Avoid package stutter:** Since callers always qualify exported names with
  the package (`user.Profile`, `orders.Create`), do not name them
  `user.UserProfile` or `orders.CreateOrder` unless multiple distinct types in
  that package require disambiguation.
- **Avoid generic packages:** Never create `util/`, `utils/`, `common/`, or
  `helpers/`; name packages for what they provide (`timefmt/`, `httpx/`,
  `pagination/`).
- **Keep constants `MixedCaps`:** Unlike Python or TypeScript, Go uses
  `MaxPageSize` / `defaultPageSize` rather than `MAX_PAGE_SIZE`.

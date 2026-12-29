# Cross-stack naming, monorepo layout, and sources

Use this reference when organizing a multi-app or full-stack repository,
aligning API schemas and frontend hooks across language boundaries, or verifying
the official sources behind these conventions.

## Monorepo and multi-service project layout

Match the existing workspace structure first. For greenfield repositories that
combine backend services and frontend/mobile clients, keep each runtime's
idioms intact inside its own app root:

```text
my-project/
├── apps/                       # Or services/ + clients/
│   ├── api/                    # Backend service (e.g., FastAPI, Django, NestJS, Go, Spring, .NET)
│   ├── web/                    # Frontend web app (e.g., Next.js, Nuxt, SvelteKit, React)
│   └── mobile/                 # Mobile app (e.g., React Native / Expo)
├── packages/                   # Shared packages (e.g., OpenAPI clients, UI primitives)
└── docs/
```

- Keep top-level workspace directories in `kebab-case` (or `snake_case` if
  only Python tooling exists).
- Never force Python files into `PascalCase`/`kebab-case` to match TypeScript,
  Go packages into `snake_case`, or TypeScript component symbols into
  `snake_case` to match Python. Respect each language's native style within its
  own root.

## Cross-stack API contract and hook alignment

When TypeScript/JavaScript frontends (Next.js, React, Vue/Nuxt, SvelteKit,
React Native) consume Python (FastAPI/Django) or Go/.NET/Spring backends:

1. **JSON payload casing (`snake_case` vs `camelCase`):**
   - Pick **one** wire casing across the HTTP boundary and document it.
   - In **FastAPI / Pydantic v2**, if the wire contract uses `camelCase` while
     Python stays `snake_case`, translate cleanly at the schema boundary with
     `pydantic.alias_generators.to_camel`:

     ```python
     from pydantic import BaseModel, ConfigDict
     from pydantic.alias_generators import to_camel

     class ApiModel(BaseModel):
         model_config = ConfigDict(
             alias_generator=to_camel,
             validate_by_name=True,   # Pydantic v2.11+ (use populate_by_name=True on <2.11)
             validate_by_alias=True,
         )
     ```

   - In **Go / Java / C#**, use struct/serializer tags (`json:"user_id"` or
     `json:"userId"`, Jackson `@JsonNaming`, `System.Text.Json` naming policy)
     so internal language identifiers stay idiomatic.
   - If the wire contract stays `snake_case` (common with OpenAPI codegen or
     Python-first APIs), keep generated TypeScript DTO types matching the
     OpenAPI schema directly rather than hand-renaming fields inconsistently.
2. **Resource and hook/composable symmetry:** Align frontend query/mutation
   hooks or composables and API client functions with the backend resource and
   operation:

   | Backend endpoint & operation | Frontend API client function | Hook / Composable (React / Vue) |
   | --- | --- | --- |
   | `GET /user-profiles` (`list_user_profiles`) | `fetchUserProfiles` / `listUserProfiles` | `useUserProfiles` |
   | `GET /user-profiles/{user_id}` (`get_user_profile`) | `fetchUserProfile` / `getUserProfile` | `useUserProfile` |
   | `POST /user-profiles` (`create_user_profile`) | `createUserProfile` | `useCreateUserProfile` |
   | `PATCH /user-profiles/{user_id}` (`update_user_profile`) | `updateUserProfile` | `useUpdateUserProfile` |

3. **Keep persistence out of public naming:** Do not leak database table names
   or internal ORM suffixes (`_tbl`, `InDB`, `JpaEntity`) into frontend
   TypeScript types or URL route segments.

## Authoritative sources

### Python (FastAPI & Django)

- [PEP 8 – Style Guide for Python Code: Naming Conventions](https://peps.python.org/pep-0008/#naming-conventions) — normative standard for packages, modules, classes, exceptions, functions, variables, and constants.
- [Ruff `pep8-naming` rules (`N801`–`N818`, `N999`)](https://docs.astral.sh/ruff/rules/#pep8-naming-n) and [stdlib module shadowing (`A005`)](https://docs.astral.sh/ruff/rules/stdlib-module-shadowing/) — machine-checked naming rules.
- [pytest Good Practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html) — test discovery, import modes, and duplicate basenames.
- [FastAPI: Bigger Applications – Multiple Files](https://fastapi.tiangolo.com/tutorial/bigger-applications/), [Dependencies (`Annotated`)](https://fastapi.tiangolo.com/tutorial/dependencies/), and [Generating SDKs (`operationId`)](https://fastapi.tiangolo.com/advanced/generate-clients/).
- [Pydantic Alias Generator (`to_camel`, `to_snake`, `AliasGenerator`)](https://docs.pydantic.dev/latest/api/config/#pydantic.config.ConfigDict.alias_generator) and [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/).
- [Django Coding Style](https://docs.djangoproject.com/en/stable/internals/contributing/writing-code/coding-style/), [system checks (field and model names)](https://docs.djangoproject.com/en/stable/ref/checks/), and [applications (`AppConfig.label`)](https://docs.djangoproject.com/en/stable/ref/applications/).
- [Django REST Framework Routers](https://www.django-rest-framework.org/api-guide/routers/) and [ViewSets (`@action` names and URLs)](https://www.django-rest-framework.org/api-guide/viewsets/).

### TypeScript / Node.js / React / Next.js / Expo / Vue / Svelte

- [TypeScript Coding Guidelines](https://github.com/microsoft/TypeScript/wiki/Coding-guidelines) and [TypeScript Do's and Don'ts](https://www.typescriptlang.org/docs/handbook/declaration-files/do-s-and-don-ts.html).
- [NestJS First Steps](https://docs.nestjs.com/first-steps) and [Controllers](https://docs.nestjs.com/controllers) — CLI dot-suffixed `kebab-case` file conventions.
- [React Docs: Custom Hooks](https://react.dev/learn/reusing-logic-with-custom-hooks#hook-names-always-start-with-use), [Responding to Events](https://react.dev/learn/responding-to-events), and [`eslint-plugin-react-hooks`](https://www.npmjs.com/package/eslint-plugin-react-hooks).
- [Next.js App Router File-system Conventions](https://nextjs.org/docs/app/api-reference/file-conventions), [Project Structure](https://nextjs.org/docs/app/getting-started/project-structure), [Parallel Routes (`default`)](https://nextjs.org/docs/app/api-reference/file-conventions/parallel-routes), [`not-found`](https://nextjs.org/docs/app/api-reference/file-conventions/not-found), and [icons](https://nextjs.org/docs/app/api-reference/file-conventions/metadata/app-icons).
- [Next.js 16 upgrade guide](https://nextjs.org/docs/app/guides/upgrading/version-16), [middleware to proxy](https://nextjs.org/docs/messages/middleware-to-proxy), and [dynamic segment checks (source)](https://github.com/vercel/next.js/blob/v16.5.3/packages/next/src/shared/lib/router/utils/sorted-routes.ts).
- [Expo Router File Conventions & Platform Extensions](https://docs.expo.dev/router/create-pages/), [Not Found Routes](https://docs.expo.dev/router/error-handling/), [API routes](https://docs.expo.dev/router/web/api-routes/), [middleware](https://docs.expo.dev/router/web/middleware/), [shared routes](https://docs.expo.dev/router/advanced/shared-routes/), and [reserved paths](https://docs.expo.dev/router/reference/reserved-paths/).
- [Android resource filename error (APT0000)](https://learn.microsoft.com/en-us/dotnet/android/messages/apt0000) — allowed characters in `res/`.
- [Vue 3 Style Guide](https://vuejs.org/style-guide/rules-essential.html) (multi-word component rule) and [strongly recommended rules](https://vuejs.org/style-guide/rules-strongly-recommended.html) (filename and prop casing).
- Nuxt 4: [`components/`](https://nuxt.com/docs/4.x/directory-structure/app/components), [`server/`](https://nuxt.com/docs/4.x/directory-structure/server), [`server/api/`](https://nuxt.com/docs/4.x/directory-structure/server/api), [upgrade guide (`app/` layout)](https://nuxt.com/docs/4.x/getting-started/upgrade), and [Nuxt ESLint exemptions (multi-word rule)](https://github.com/nuxt/eslint/blob/main/packages/eslint-config/src/configs/disables.ts).
- [SvelteKit Routing](https://svelte.dev/docs/kit/routing) (`+page`, `+layout`, `+server`), [Advanced routing](https://svelte.dev/docs/kit/advanced-routing) (matchers, layout resets), and [Migrating to SvelteKit 3](https://svelte.dev/docs/kit/migrating-to-sveltekit-3) (`#lib`, `src/params.ts`, server-only and remote filenames).

### Go, Java (Spring Boot), and C# (.NET)

- [Effective Go: Names](https://go.dev/doc/effective_go#names) and [Go Style Decisions / CodeReviewComments](https://google.github.io/styleguide/go/decisions).
- [`go` command: build constraints](https://pkg.go.dev/cmd/go#hdr-Build_constraints) and [the GOOS/GOARCH list (source)](https://github.com/golang/go/blob/master/src/internal/syslist/syslist.go).
- [Oracle Java Code Conventions: Naming](https://www.oracle.com/java/technologies/javase/codeconventions-namingconventions.html) and [Google Java Style: constants](https://google.github.io/styleguide/javaguide.html#s5.2.4-constant-names).
- [Spring Boot Structuring Your Code](https://docs.spring.io/spring-boot/reference/using/structuring-your-code.html), [Spring Data custom implementations (`*Impl`)](https://docs.spring.io/spring-data/jpa/reference/repositories/custom-implementations.html), and [Maven Failsafe test inclusion](https://maven.apache.org/surefire/maven-failsafe-plugin/examples/inclusion-exclusion.html).
- [Microsoft C# Identifier Names](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/identifier-names), [ASP.NET Core 3.0 breaking changes (`Async` trimmed from action names)](https://learn.microsoft.com/en-us/dotnet/core/compatibility/3.0), and [.NET General Naming Conventions](https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/general-naming-conventions).

## Agent Skills format

- [Agent Skills Specification](https://agentskills.io/specification)

Check installed framework versions in `package.json`, `pyproject.toml`,
`go.mod`, `pom.xml`/`build.gradle`, or `*.csproj` when a filename convention
depends on a specific version (such as Next.js `proxy.ts` vs `middleware.ts` or
Svelte 5 `.svelte.ts`).

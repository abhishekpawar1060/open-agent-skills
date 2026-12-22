---
name: naming-project-conventions
description: Naming conventions for files, folders, and code identifiers in application codebases across Python (FastAPI, Django/DRF), TypeScript/JavaScript (React, Next.js, React Native/Expo, Vue/Nuxt, SvelteKit, NestJS/Express/Fastify/Hono), Go, Java (Spring Boot), and C# (.NET). Use when creating, naming, renaming, structuring, or reviewing project directories, modules, routes, components, hooks, composables, controllers, services, DTOs, or interfaces. Not for database tables, schemas, Redis keys, or Kafka messaging objects.
license: MIT
metadata:
  version: "0.1.0"
---

# Project Naming Conventions

Produce names for files, folders, and code identifiers that match language and
framework rules, respect existing repository style, and stay easy to search and
maintain across backend, frontend, and mobile projects.

## Scope and boundaries

- **In scope:** Project directory layout, filenames, modules, packages,
  routes/endpoints, components, hooks/composables, controllers, services,
  DTOs/schemas, exceptions/errors, interfaces, and cross-stack API contract
  naming alignment.
- **Out of scope:** Database objects (tables, columns, indexes, constraints,
  collections), Redis keys, and Kafka topics/consumer groups. Use the sibling
  `naming-conventions` skill for database and messaging objects.

## Workflow

1. **Inspect local context first.** Check adjacent files, existing folder
   naming, linter/formatter config (`pyproject.toml`, `eslint.config.*`,
   `tsconfig.json`, `.editorconfig`, `go.mod`), and project docs (`CLAUDE.md`,
   `CONTRIBUTING.md`). Follow the established repository convention unless it
   conflicts with a language or framework rule.
2. **Distinguish hard rules from team conventions.** Separate mandatory
   language/framework constraints (for example, Next.js `page.tsx`, SvelteKit
   `+page.svelte`, React/Vue `use*` hooks/composables, Go exported `PascalCase`
   and `internal/`, Java class-filename matching) from project style choices
   (for example, `PascalCase.tsx` vs `kebab-case.tsx` for React components).
3. **Read only the matching reference(s) below.** Load the file(s) for the
   target stack rather than mixing idioms across languages.
4. **Propose or review names concretely.** For greenfield projects, recommend a
   clear default and note meaningful tradeoffs. For reviews, cite exact paths
   or symbols and explain the practical impact (broken routing, compiler
   visibility, linter failure, or shadowing) rather than personal preference.
5. **Validate names when helpful.** Run `scripts/validate_name.py` to check
   candidate names against standard casing and framework rules.

## Which reference to read

| Stack / concern | Read |
| --- | --- |
| FastAPI & Python modules, packages, routers, Pydantic schemas, dependencies | [references/fastapi.md](references/fastapi.md) |
| Django & DRF apps, models, views, serializers, ViewSets, URLs | [references/django-drf.md](references/django-drf.md) |
| Node.js backends: NestJS, Express, Fastify, Hono, Prisma/Drizzle | [references/node-backend.md](references/node-backend.md) |
| React & TypeScript components, hooks, props, event handlers, context | [references/react.md](references/react.md) |
| Next.js App Router & Pages Router special files, segments, groups, slots | [references/nextjs.md](references/nextjs.md) |
| React Native & Expo Router layouts, routes, and platform extensions | [references/react-native-expo.md](references/react-native-expo.md) |
| Vue 3 & Nuxt components, composables, Pinia stores, and Nitro server routes | [references/vue-nuxt.md](references/vue-nuxt.md) |
| Svelte & SvelteKit `+` route files, `.svelte.ts` runes modules, `$lib` | [references/sveltekit.md](references/sveltekit.md) |
| Go packages, `cmd/`, `internal/`, initialisms, getters, `-er` interfaces | [references/go.md](references/go.md) |
| Java (Spring Boot) & C# (.NET) packages/namespaces, interfaces, async, exceptions | [references/spring-dotnet.md](references/spring-dotnet.md) |
| Monorepo layout, cross-stack API payload/hook alignment, and official sources | [references/cross-stack-and-sources.md](references/cross-stack-and-sources.md) |

## Universal principles

- **Follow local precedent first:** Never introduce a second naming style into
  an existing directory without an explicit migration request.
- **Keep each language idiomatic:** Do not force Python modules into
  `camelCase`, Go packages into `snake_case`, or C# interfaces to drop `I*` just
  to match another language in the same monorepo.
- **Name for domain responsibility, not generic buckets:** Avoid catch-all
  modules or packages like `utils`, `helpers`, `common`, `manager`, `data`, or
  `misc` when a specific domain noun fits.
- **Avoid misleading abbreviations:** Spell words out unless the abbreviation
  is standard in the language or codebase (`id`, `url`, `api`, `http`, `dto`,
  `ui`). Follow each language's initialism rule (`HTTPClient` in Go/Python vs
  `HttpClient` in C#/Java if repo style dictates).
- **Respect filesystem portability:** On Windows and macOS default
  case-insensitive filesystems, renaming only letter case (`UserCard.tsx` to
  `userCard.tsx`) causes subtle Git and Linux CI bugs. Always use `git mv` when
  changing only case.

## Validate a name

Run `scripts/validate_name.py` from this skill directory:

```bash
python scripts/validate_name.py <kind> <name>
```

Supported kinds include generic cases (`snake-case`, `kebab-case`,
`pascal-case`, `camel-case`, `upper-snake-case`), Python/FastAPI
(`python-module`, `python-package`, `python-exception`), React/Next.js/Expo
(`react-component`, `react-hook`, `next-segment`, `next-special-file`,
`expo-special-file`, `rn-platform-file`), Node/Vue/Svelte (`nestjs-file`,
`vue-component`, `vue-composable`, `nuxt-api-route`, `svelte-special-file`),
and Go/Java/.NET (`go-package`, `go-file`, `java-class-file`, `dotnet-interface`).

# Svelte and SvelteKit naming conventions

Use this reference when naming or reviewing Svelte components, Svelte 5 runes
modules, SvelteKit route files, server load/action endpoints, and `src/lib/`
folders.

## Check the SvelteKit major version first

Read the `@sveltejs/kit` version in `package.json`; these names changed in 3:

| Concern | SvelteKit 3+ | SvelteKit 2 and earlier |
| --- | --- | --- |
| Library import | `#lib/...` with a file extension (`#lib/state/cart.svelte.ts`), declared under `imports` in `package.json` | `$lib/...` |
| Param matchers | One `src/params.ts` | One file per matcher in `src/params/` |
| Server-only names | Any `server` filename segment, any `server/` directory | `*.server.ts`, `src/lib/server/` |

`$lib` is not generated in SvelteKit 3, so proposing it there gives unresolved
modules. Match what the project already uses.

## Hard rules vs. team conventions

- **Svelte / SvelteKit requirements:**
  - Files inside `src/routes/` prefixed with `+` (`+page.svelte`, `+page.ts`,
    `+page.server.ts`, `+layout.svelte`, `+layout.ts`, `+layout.server.ts`,
    `+server.ts`, `+error.svelte`) are **reserved SvelteKit routing files**. Any
    spelling or casing variation breaks routing.
  - Component identifiers imported in `.svelte` templates **must** start with
    an uppercase letter (`<UserCard />`) so the Svelte compiler distinguishes
    them from HTML tags.
  - Svelte 5 runes (`$state`, `$derived`, `$effect`) used outside `.svelte`
    files require `.svelte.ts` or `.svelte.js` file extensions.
- **Team conventions:** Non-route filenames (`PascalCase.svelte` vs
  `kebab-case.svelte` inside `src/lib/components/`), `src/lib/`
  subfolder layout, and store/state class naming.

## SvelteKit routing files (exact reserved names)

| File | Role | Execution context |
| --- | --- | --- |
| `+page.svelte` | Page UI component for a route | SSR + Client |
| `+page.ts` (`+page.js`) | Universal `load` function (no private secrets) | Server + Client |
| `+page.server.ts` (`+page.server.js`) | Server-only `load` and form `actions` | Server only |
| `+layout.svelte` | Shared UI wrapper for segment and child routes | SSR + Client |
| `+layout.ts` / `+layout.server.ts` | Universal / server-only layout `load` | Both / Server only |
| `+server.ts` (`+server.js`) | API endpoint exporting `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Server only |
| `+error.svelte` | Error boundary UI for the segment and descendants | SSR + Client |
| `src/hooks.server.ts` / `src/hooks.client.ts` / `src/hooks.ts` | Server, client, and universal (`reroute`, `transport`) hooks | Server / Client / Both |
| `src/params.ts` (SvelteKit 3+) | All matchers in one file: `export const params = defineParams({ integer: ... })` from `@sveltejs/kit/params`; the object key is the matcher name in `[id=integer]`. Files under `src/params/` are not picked up | Universal |
| `src/params/<matcher>.ts` (SvelteKit 2 and earlier) | One matcher per file, exporting `match` (e.g., `integer.ts` used as `[id=integer]`) | Universal |

- **Coexisting `+page.svelte` and `+server.ts`:** Unlike Next.js App Router,
  they can live in the same folder if needed, where content negotiation (`Accept`
  header) determines which runs—avoid doing so unintentionally if the route is
  purely an API endpoint under `src/routes/api/`.

## SvelteKit route folder conventions

| Folder syntax | Purpose | Affects URL? | Example |
| --- | --- | --- | --- |
| `segment/` | Standard URL segment (`kebab-case`) | Yes (`/reset-password`) | `src/routes/reset-password/+page.svelte` |
| `[param]/` | Dynamic single URL parameter | Yes (`/orders/42`) | `src/routes/orders/[orderId]/+page.svelte` |
| `[param=matcher]/` | Dynamic parameter validated by a matcher: a key in `src/params.ts` (3+) or `src/params/<matcher>.ts` (2) | Yes | `src/routes/users/[id=uuid]/+page.svelte` |
| `[...rest]/` | Rest / catch-all route parameter | Yes | `src/routes/docs/[...slug]/+page.svelte` |
| `[[optional]]/` | Optional parameter | Yes | `src/routes/[[lang]]/about/+page.svelte` |
| `(group)/` | Layout group (organizes or applies `+layout.svelte` without changing URL) | **No** | `src/routes/(app)/dashboard/+page.svelte` |
| `+page@<segment>.svelte` / `+layout@.svelte` | Break out of inherited layout hierarchy | **No** | `src/routes/(app)/login/+page@.svelte` |

## Components, runes modules, and `src/lib/` conventions

| Artifact | Pattern | Examples | Notes |
| --- | --- | --- | --- |
| Reusable component file | `PascalCase.svelte` (or match repo `kebab-case.svelte`) | `src/lib/components/OrderTable.svelte` | Component import name is always `PascalCase`. |
| Svelte 5 runes module | `<name>.svelte.ts` (`camelCase` or `kebab-case`) | `src/lib/state/cart.svelte.ts` | Required for `$state`/`$derived` outside `.svelte` files. |
| Svelte 4 / readable store | `<name>.ts` or `<name>.store.ts` | `src/lib/stores/session.ts` | Prefer `.svelte.ts` in Svelte 5 projects. |
| Server-only module | `<name>.server.ts` or under `src/lib/server/` | `src/lib/server/auth.ts` | Importing it into client code fails the build. SvelteKit 3: any filename with a `server` segment (including plain `server.ts`) and any `server/` directory outside `src/routes` and `static` is server-only, so do not use `server` casually for client-safe code. |
| Remote functions module | `<name>.remote.ts` or `remote.ts` | `src/lib/orders.remote.ts` | Reserved: it errors unless `experimental.remoteFunctions` is enabled, and it must not sit in a `server/` directory. Do not use `remote` as an ordinary filename segment. |
| Form action names (`+page.server.ts`) | `camelCase` or `kebab-case` matching `?/<action>` | `actions = { updateProfile, deleteItem }` | Never mix `default` and named actions in the same `+page.server.ts` (SvelteKit error). |
| Route handler functions (`+server.ts`) | Exact uppercase HTTP method exports | `export const GET: RequestHandler = ...` | Use `POST`, `PUT`, `PATCH`, `DELETE`. |

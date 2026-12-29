# Next.js naming conventions

Use this reference when creating, naming, or reviewing routes, folders, special
files, metadata files, Server Actions, and route handlers in Next.js projects
(App Router and Pages Router).

## Hard rules vs. team conventions

- **Framework-mandated filenames:** Next.js App Router relies on exact lowercase
  file conventions inside `app/` (`page.tsx`, `layout.tsx`, `route.ts`, etc.).
  Renaming them (`Page.tsx`, `HomePage.tsx`) breaks routing, layouts, or error
  boundaries.
- **Routing folder syntax:** `[param]`, `[...param]`, `[[...param]]`,
  `(group)`, `_private`, `@slot`, and `(.)intercept` have special Next.js
  compiler semantics. Never use parentheses, brackets, leading underscores, or
  `@` casually in `app/` folder names unless you intend that routing behavior.
- **Team conventions:** Casing of URL route segments (prefer `kebab-case`),
  colocated private component filenames (`kebab-case.tsx` vs `PascalCase.tsx`),
  and whether `src/` is used (`src/app/` vs `app/`).

## App Router special files (exact lowercase names)

Each file supports `.js`, `.jsx`, `.ts`, or `.tsx` as appropriate (`.ts` for
non-JSX modules like `route.ts` and `proxy.ts`, `.tsx` for UI components and for
`route.tsx` handlers that return `ImageResponse` JSX).

| File | Role in App Router |
| --- | --- |
| `layout` | Shared UI for a segment and its children; preserves state across navigations |
| `page` | Unique UI of a route; makes the route publicly accessible |
| `loading` | Loading UI (wraps `page` and children in React `Suspense`) |
| `not-found` | UI rendered when `notFound()` is called in the segment. Only the root `app/not-found` also handles unmatched URLs |
| `global-not-found` | App-wide 404 for unmatched URLs (experimental, requires `globalNotFound`) |
| `error` | Error boundary UI for a route segment and children (must be a Client Component) |
| `global-error` | Root error boundary wrapping the root `layout` (must define `<html>` and `<body>`) |
| `forbidden` / `unauthorized` | Custom `403` / `401` UI when `forbidden()` or `unauthorized()` is called (requires experimental `authInterrupts: true`) |
| `template` | Like `layout`, but re-mounts a fresh instance on navigation |
| `default` | Fallback for a parallel route slot on hard navigation/reload. **Next.js 16+: the build fails if a named `@slot` that can be unmatched has no `default` file** (exempt: slots inside a catch-all segment or whose parent has no child routes). Return `null` or call `notFound()` if there is nothing to show. The implicit `children` slot may need one too, otherwise a hard navigation renders a 404 |
| `route` | HTTP Route Handler (`GET`, `POST`, etc.); cannot coexist with `page` at the same segment level |
| `mdx-components` | Required at root/`src/` when using `@next/mdx` (must export `useMDXComponents`) |
| `proxy` (Next.js 16+) / `middleware` | Request boundary handler at project root or `src/`; see the version rule below |
| `instrumentation` / `instrumentation-client` | Server/client startup instrumentation hooks at project root or `src/` |

**`proxy.ts` vs `middleware.ts`:** check the Next.js major version in
`package.json` and the file's runtime before naming or renaming.

- **Next.js 15 and earlier:** `middleware.ts`, exporting `middleware`.
- **Next.js 16+, new code:** `proxy.ts`, exporting `proxy` (or a default
  export). Proxy is Node.js only; setting `runtime` in it fails the build.
- **Next.js 16+, existing `middleware.ts`:** keep it if it needs the Edge
  runtime; it is deprecated but still works. Otherwise migrate with
  `npx @next/codemod@canary middleware-to-proxy .`, which renames both the file
  and the function. Renaming only the file breaks it.

## App Router folder conventions

| Folder syntax | Purpose | Affects URL? | Example |
| --- | --- | --- | --- |
| `segment/` | Standard URL segment (use `kebab-case`) | Yes (`/user-settings`) | `app/user-settings/page.tsx` |
| `[param]/` | Dynamic single URL segment | Yes (`/orders/123`) | `app/orders/[orderId]/page.tsx` |
| `[...param]/` | Catch-all segments | Yes (`/docs/a/b`) | `app/docs/[...slug]/page.tsx` |
| `[[...param]]/` | Optional catch-all segments (matches parent too) | Yes (`/docs` and `/docs/a`) | `app/docs/[[...slug]]/page.tsx` |
| `(group)/` | Route Group for organization or scoped layouts | **No** | `app/(marketing)/about/page.tsx` -> `/about` |
| `_folder/` | Private Folder (excluded from routing; safe colocation) | **No** (not routable) | `app/dashboard/_components/chart.tsx` |
| `@slot/` | Parallel Route named slot passed as layout prop; use `camelCase` for multi-word names (`@side-bar` becomes the awkward prop `side-bar`). Add `default.tsx` by default | **No** | `app/dashboard/@analytics/page.tsx` |
| `(.)seg/`, `(..)seg/`, `(..)(..)seg/`, `(...)seg/` | Intercepting Routes (modal overlays on soft nav) | Masks target URL | `app/@modal/(.)photos/[id]/page.tsx` |

### Folder naming rules inside `app/`

1. **Use `kebab-case` for URL route segments:** `app/reset-password/page.tsx`
   produces `/reset-password`. Avoid `camelCase` or `PascalCase` route folders.
2. **Use consistent dynamic parameter names:** Choose `camelCase` (`[orderId]`,
   `[slug]`) or `snake_case` consistently for `[param]` names because the folder
   name becomes the key on the `params` object (`const { orderId } = await params`).
   **Hard rule: one dynamic name per position.** `posts/[id]/page.tsx` plus
   `posts/[slug]/edit/page.tsx` fails with "You cannot use different slug names
   for the same dynamic path". A name also cannot repeat within one path: use
   `[orderId]/items/[itemId]`, not `[id]/items/[id]`.
3. **Avoid Route Group URL collisions:** `app/(marketing)/about/page.tsx` and
   `app/(shop)/about/page.tsx` both resolve to `/about` and will fail the build.
4. **Colocate safely with `_private` folders (or outside `app/`):** If colocating
   components inside `app/`, either keep them inside `_components/` / `_lib/` or
   note that files without `page.tsx` / `route.ts` are not directly routable,
   while `_` explicitly opts the entire subtree out of routing.
5. **Do not place `page.tsx` and `route.ts` in the same folder:** They handle
   overlapping HTTP requests for the same path segment.

## Metadata file conventions

Next.js resolves specific metadata filenames inside `app/` (static assets or
dynamic code modules):

- **Icons:** `favicon.ico`, `icon.{ico,jpg,jpeg,png,svg}` or `icon.{js,ts,tsx}`,
  `apple-icon.{jpg,jpeg,png}` or `apple-icon.{js,ts,tsx}`; add a digit for
  several (`icon1.png`, `icon2.png`)
- **Social previews:** `opengraph-image.{jpg,jpeg,png,gif}` or
  `opengraph-image.{js,ts,tsx}`, `twitter-image.*`; alt text for a static image
  goes in `opengraph-image.alt.txt` / `twitter-image.alt.txt`
- **SEO & PWA:** `sitemap.xml` or `sitemap.{js,ts}`, `robots.txt` or
  `robots.{js,ts}`, `manifest.{json,webmanifest}` or `manifest.{js,ts}`

## Server Actions, Route Handlers, and Client Components

- **Client Component files:** Keep `"use client"` components focused and named
  after their UI role (`CheckoutForm.tsx` or `checkout-form.tsx`). Avoid putting
  `-client` suffixes on every file unless distinguishing a client wrapper from
  an identically named Server Component (`UserProfile.tsx` +
  `UserProfileClient.tsx` or `user-profile-client.tsx`).
- **Server Action files & functions:** Name files after the domain action
  collection (`actions.ts` inside a `_actions/` or feature folder, or
  `billing-actions.ts`) and action functions as imperative verbs
  (`createInvoice`, `updateProfile`, `deleteSession`).
- **Route Handler functions:** Next.js requires HTTP method exports in exact
  uppercase (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS`) in
  `route.ts`.

## Pages Router (legacy / existing projects)

If the project uses `pages/` instead of (or alongside) `app/`:

- Special files in `pages/`: `_app.tsx`, `_document.tsx`, `_error.tsx`,
  `404.tsx`, `500.tsx`.
- API endpoints live in `pages/api/*.ts` (e.g., `pages/api/health.ts` ->
  `/api/health`).
- Every `.tsx` file under `pages/` becomes a route—keep shared components,
  hooks, and helpers outside `pages/` (for example in `src/components/`,
  `src/hooks/`, `src/lib/`).

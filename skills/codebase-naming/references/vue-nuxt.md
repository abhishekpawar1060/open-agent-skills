# Vue 3 and Nuxt naming conventions

Use this reference when naming or reviewing Vue 3 Single File Components (SFCs),
composables, Pinia stores, props/emits, and Nuxt directory/server-route files.

## Hard rules vs. team conventions

- **Vue 3 Official Style Guide (Priority Essential):**
  - User-defined component names **must be multi-word** (e.g., `TodoItem`,
    `UserCard`) to avoid collisions with existing and future single-word HTML
    elements (`<header>`, `<menu>`, `<dialog>`). Only `App.vue` and built-in
    Vue components (`<Transition>`, `<Component>`) are exempt. Enforced by
    ESLint `vue/multi-word-component-names`.
  - In Nuxt the rule does not apply to `pages/`, `layouts/`, `app.vue`, or
    `error.vue`, whose names come from the router or framework: never rename
    `pages/index.vue` or `layouts/default.vue`. Nor does it apply to files in
    `components/` subfolders, where the folder prefix supplies the other word
    (`components/base/Button.vue` is `<BaseButton />`).
  - Props and emitted event names have distinct casing norms in templates vs
    `<script setup>`.
- **Nuxt conventions:** `pages/`, `layouts/`, `middleware/`, `composables/`,
  and `server/api/` have framework auto-import and file-routing behavior. Match
  Nuxt's reserved directory names and HTTP method file suffixes.

## Vue 3 components and files

| Artifact | Official / idiomatic rule | Examples | Avoid |
| --- | --- | --- | --- |
| SFC component file | Multi-word `PascalCase.vue` (or match repo `kebab-case.vue`) | `UserProfileCard.vue`, `OrderSummaryModal.vue` | `Card.vue`, `User.vue`, `Item.vue` |
| Base / UI primitive component | Consistent prefix (`Base*`, `App*`, or `Ui*`) | `BaseButton.vue`, `BaseInput.vue`, `AppIcon.vue` | Mixing `BaseButton.vue` and `VInput.vue` |
| Single-instance layout component | Optional team convention: `The*` prefix (no longer in the Vue style guide); keep it only if the repo uses it | `TheNavbar.vue`, `TheSidebar.vue`, `TheFooter.vue` | `Header.vue` |
| Tightly coupled child component | `<Parent><Child>.vue` prefix | `TodoList.vue`, `TodoListItem.vue`, `TodoListItemButton.vue` | `ListItem.vue` detached from parent context |
| Template component tags | `PascalCase` in SFC templates (or consistent `kebab-case` in DOM templates) | `<UserProfileCard />` | Mixing `<user-card>` and `<UserCard>` in one file |
| Prop declaration / usage | `camelCase` in declarations; either casing in SFC templates if consistent; `kebab-case` required only in in-DOM templates | `defineProps<{ isLoading: boolean }>()` -> `:is-loading="true"` or `:isLoading="true"` | Mixing both casings in one project; `camelCase` attributes in in-DOM templates |
| Emitted events | `camelCase` in `<script setup>`, `kebab-case` listeners in templates | `defineEmits<{ itemSelected: [id: string] }>()` -> `@item-selected="..."` | Vue 3 auto-transforms event case; avoid `on*` prefixes on emit names. |
| Composable file & function | `use<DescriptiveName>.ts` (`camelCase` starting with `use`) | `useAuthSession.ts` exporting `useAuthSession` | `useData.ts`, `authHelper.ts` (if calling `ref`/`onMounted`) |
| Pinia store | `use<Domain>Store` in `stores/<domain>.ts` (or `use<Domain>Store.ts`) | `stores/cart.ts` exporting `useCartStore` | `cartStore.ts` exporting `store` |

## Nuxt directory and routing conventions

Nuxt auto-imports components, composables, and utils from specific folders. Check
the Nuxt major version, `nuxt.config.ts`, and existing structure before placing
files:

- **Nuxt 4 default:** `app/` holds `components/`, `composables/`, `layouts/`,
  `middleware/`, `pages/`, `plugins/`, `utils/`, `app.vue`, and `error.vue`.
  `server/`, `shared/`, `public/`, `modules/`, and `layers/` stay at the project
  root; inside `app/` they are not picked up.
- **Nuxt 3, or a Nuxt 4 project still on the old structure:** everything stays at
  the root.
- **Code used by both app and server** goes in `shared/utils/` or
  `shared/types/` (auto-imported).

| Directory / file | Nuxt behavior | Naming pattern | Examples |
| --- | --- | --- | --- |
| `pages/` | File-system UI routes | `kebab-case.vue`, `[param].vue`, `[...slug].vue`, `[[optional]].vue` | `pages/user-settings.vue`, `pages/orders/[orderId].vue` |
| `layouts/` | Shared layout wrappers | `default.vue` or `kebab-case.vue` | `layouts/default.vue`, `layouts/auth-shell.vue` |
| `middleware/` | Route middleware | `kebab-case.ts` (`*.global.ts` for global middleware) | `middleware/require-auth.ts`, `middleware/locale.global.ts` |
| `plugins/` | App plugins (auto-loaded) | `kebab-case.ts` (`.client.ts` / `.server.ts` suffixes) | `plugins/api-client.ts`, `plugins/analytics.client.ts` |
| `composables/` | Auto-imported top-level files | `use<Name>.ts` or `use-<name>.ts` | `composables/useAuth.ts` |
| `components/` | Auto-imported (prefixed by subfolder path unless `pathPrefix: false`) | `PascalCase.vue` repeating the folder path | `components/base/BaseButton.vue` -> `<BaseButton />` |
| `server/api/` | Nitro API endpoints under `/api/*` | `<name>.<method>.ts` (`get`, `post`, `put`, `patch`, `delete`) | `server/api/orders.get.ts`, `server/api/orders/[id].delete.ts` |
| `server/routes/` | Nitro root routes (no `/api` prefix) | `<name>.ts` or `<name>.<method>.ts` | `server/routes/health.get.ts`, `server/routes/sitemap.xml.ts` |
| `server/middleware/` | Runs on every server request | `kebab-case.ts` | `server/middleware/request-logger.ts` |
| `error.vue` | Root error page | Exact lowercase `error.vue` | `error.vue` |
| `app.vue` | Root application entry | Exact lowercase `app.vue` | `app.vue` |

### Nuxt-specific pitfalls to watch

- **Component path prefixing:** Nuxt prepends folder names and removes duplicated
  segments. `components/user/UserCard.vue` is `<UserCard />`, not
  `<UserUserCard />`, and `components/base/foo/Button.vue` is
  `<BaseFooButton />`. Prefer the full name as the filename
  (`base/foo/BaseFooButton.vue`). Matching is by exact word, so a plural folder
  does not dedupe: `components/users/UserCard.vue` is `<UsersUserCard />`.
  Folders in parentheses, such as `(base)/`, add no prefix.
- **Un-suffixed `server/api/*.ts` files:** they accept **all** HTTP methods.
  Prefer explicit suffixes (`users.get.ts`, `users.post.ts`), but do not rely on
  an automatic 405: in Nuxt, an unmatched method falls through to the page
  renderer. If clients need a 405, add an unsuffixed handler or a check that
  returns it.
- **Server route parameters:** use `[id].get.ts`, `[...slug].ts`, or `[...].ts`.
  Optional `[[param]]` works in `pages/` only, not in `server/`. An environment
  suffix comes after the method (`users.get.dev.ts`; `.dev`, `.prod`,
  `.prerender`).

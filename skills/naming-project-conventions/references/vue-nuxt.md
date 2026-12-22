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
| Single-instance layout component | `The*` prefix (used once per page) | `TheNavbar.vue`, `TheSidebar.vue`, `TheFooter.vue` | `MainNavbar.vue`, `Header.vue` |
| Tightly coupled child component | `<Parent><Child>.vue` prefix | `TodoList.vue`, `TodoListItem.vue`, `TodoListItemButton.vue` | `ListItem.vue` detached from parent context |
| Template component tags | `PascalCase` in SFC templates (or consistent `kebab-case` in DOM templates) | `<UserProfileCard />` | Mixing `<user-card>` and `<UserCard>` in one file |
| Prop declaration / usage | `camelCase` in `<script setup>`, `kebab-case` in templates | `defineProps<{ isLoading: boolean }>()` -> `:is-loading="true"` | `camelCase` attributes in DOM templates |
| Emitted events | `camelCase` in `<script setup>`, `kebab-case` listeners in templates | `defineEmits<{ itemSelected: [id: string] }>()` -> `@item-selected="..."` | Vue 3 auto-transforms event case; avoid `on*` prefixes on emit names. |
| Composable file & function | `use<DescriptiveName>.ts` (`camelCase` starting with `use`) | `useAuthSession.ts` exporting `useAuthSession` | `useData.ts`, `authHelper.ts` (if calling `ref`/`onMounted`) |
| Pinia store | `use<Domain>Store` in `stores/<domain>.ts` (or `use<Domain>Store.ts`) | `stores/cart.ts` exporting `useCartStore` | `cartStore.ts` exporting `store` |

## Nuxt directory and routing conventions

Nuxt auto-imports components, composables, and utils from specific root (or
`app/` in Nuxt 4 compatibility layout) folders—check `nuxt.config.ts` and
existing structure before placing files:

| Directory / file | Nuxt behavior | Naming pattern | Examples |
| --- | --- | --- | --- |
| `pages/` | File-system UI routes | `kebab-case.vue`, `[param].vue`, `[...slug].vue`, `[[optional]].vue` | `pages/user-settings.vue`, `pages/orders/[orderId].vue` |
| `layouts/` | Shared layout wrappers | `default.vue` or `kebab-case.vue` | `layouts/default.vue`, `layouts/auth-shell.vue` |
| `middleware/` | Route middleware | `kebab-case.ts` (`*.global.ts` for global middleware) | `middleware/require-auth.ts`, `middleware/locale.global.ts` |
| `plugins/` | App plugins (auto-loaded) | `kebab-case.ts` (`.client.ts` / `.server.ts` suffixes) | `plugins/api-client.ts`, `plugins/analytics.client.ts` |
| `composables/` | Auto-imported top-level files | `use<Name>.ts` or `use-<name>.ts` | `composables/useAuth.ts` |
| `components/` | Auto-imported (prefixed by subfolder path unless `pathPrefix: false`) | Multi-word `PascalCase.vue` | `components/orders/OrderRow.vue` -> `<OrdersOrderRow />` |
| `server/api/` | Nitro API endpoints under `/api/*` | `<name>.<method>.ts` (`get`, `post`, `put`, `patch`, `delete`) | `server/api/orders.get.ts`, `server/api/orders/[id].delete.ts` |
| `server/routes/` | Nitro root routes (no `/api` prefix) | `<name>.ts` or `<name>.<method>.ts` | `server/routes/health.get.ts`, `server/routes/sitemap.xml.ts` |
| `server/middleware/` | Runs on every server request | `kebab-case.ts` | `server/middleware/request-logger.ts` |
| `error.vue` | Root error page | Exact lowercase `error.vue` | `error.vue` |
| `app.vue` | Root application entry | Exact lowercase `app.vue` | `app.vue` |

### Nuxt-specific pitfalls to watch

- **Component path prefixing:** Because Nuxt prepends nested folder names to
  auto-imported component names (`components/user/UserCard.vue` becomes
  `<UserUserCard />`), avoid repeating the folder word in the filename unless
  `pathPrefix: false` is configured.
- **Un-suffixed `server/api/*.ts` files:** Files without `.get` / `.post`
  accept **all** HTTP methods; prefer explicit method suffixes
  (`users.get.ts`, `users.post.ts`) so Nitro returns `405 Method Not Allowed`
  automatically for unsupported methods.

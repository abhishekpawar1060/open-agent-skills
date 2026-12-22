# React and TypeScript naming conventions

Use this reference when naming or reviewing React components, custom hooks,
props types, event handlers, context providers, utility modules, and tests in
TypeScript or JavaScript React projects.

## Hard rules vs. team conventions

- **React JSX & static-analysis rules:**
  - Component identifiers rendered in JSX **must** start with an uppercase
    letter (`<UserCard />`); lowercase tags (`<userCard />`) are treated by JSX
    as built-in DOM/HTML elements.
  - Custom Hook identifiers **must** start with `use` followed by an uppercase
    letter (`useAuth`, `useDebounce`). React and `eslint-plugin-react-hooks`
    (`react-hooks/rules-of-hooks`) rely on the `use*` prefix to detect hooks
    and enforce top-level call rules. Conversely, do **not** prefix plain
    non-hook helper functions with `use` (use `get*`, `build*`, `format*`).
- **Team conventions (follow existing repo first):** Component file casing
  (`PascalCase.tsx` vs `kebab-case.tsx`), `type` vs `interface` for props, and
  export style (named vs default).

## Files and folders

| Artifact | Options & default guidance | Examples | Notes |
| --- | --- | --- | --- |
| Component file | Match repo: `PascalCase.tsx` (classic React) or `kebab-case.tsx` (common in Next.js/shadcn) | `UserProfileCard.tsx` or `user-profile-card.tsx` | Use `.tsx` only when the file contains JSX; use `.ts` otherwise. |
| Hook file | Match repo: `useCamelCase.ts` (classic) or `use-kebab-case.ts` | `useAuthSession.ts` or `use-auth-session.ts` | Exported symbol inside is always `useAuthSession`. |
| Utility / service file | Match repo: `camelCase.ts` or `kebab-case.ts` | `formatCurrency.ts` or `format-currency.ts` | Name by capability, not `utils.ts` or `helpers.ts` when possible. |
| Type-only file | `kebab-case.ts` or `camelCase.ts` | `user.types.ts` or `user.ts` | Avoid `.d.ts` unless writing ambient module declarations. |
| Context file | `<Domain>Context.tsx` or `<domain>-context.tsx` | `ThemeContext.tsx` | Export `ThemeProvider` and `useTheme`. |
| Test file | `<Target>.test.tsx` / `<target>.test.ts` | `UserCard.test.tsx`, `useDebounce.test.ts` | Match the source file's exact basename and casing. |
| Storybook story | `<Component>.stories.tsx` | `Button.stories.tsx` | Match component file basename. |
| Non-route directories | `kebab-case` (or `camelCase` if repo uses it) | `components/`, `hooks/`, `feature-flags/` | In Next.js `app/`, prefer `kebab-case` or `_private` folders. |

### Choosing between `PascalCase.tsx` and `kebab-case.tsx`

- **If the repo already uses one style, keep it.** Never mix `UserCard.tsx` and
  `user-avatar.tsx` inside the same folder.
- **For greenfield React (Vite/SPA) projects:** `PascalCase.tsx` for component
  files (`UserCard.tsx`) gives a 1:1 match with the component symbol and is the
  most common React community convention.
- **For greenfield Next.js App Router projects:** `kebab-case.tsx`
  (`user-card.tsx`) avoids case-sensitivity conflicts between macOS/Windows
  (case-insensitive by default) and Linux CI/Docker (case-sensitive), and aligns
  with Next.js lowercase route files (`page.tsx`, `layout.tsx`).
- **Always use `git mv`** when renaming a file purely to change letter casing
  (e.g., `userCard.tsx` -> `UserCard.tsx`).

## Code identifiers

| Identifier | Pattern | Examples | Avoid |
| --- | --- | --- | --- |
| Component function / class | `PascalCase` | `UserProfileCard`, `OrderSummaryModal` | `userProfileCard`, `Component1` |
| Custom hook | `camelCase` starting with `use` | `useAuthSession`, `useDebouncedValue` | `authHook`, `getUserHook`, `useHelper` (if not calling hooks) |
| Props type / interface | `<ComponentName>Props` | `UserCardProps`, `ButtonProps` | `IUserCardProps`, `Props` (when exported) |
| TypeScript `type` / `interface` | `PascalCase` (no `I` or `T` prefix) | `UserProfile`, `OrderStatus`, `ApiError` | `IUserProfile`, `TUserStatus` |
| Generic type parameter | Single capital (`T`) or descriptive `T<Name>` / `<Name>T` | `T`, `TData`, `TError` | `t`, `type1` |
| Internal event handler | `handle<Target><Event>` | `handleSubmit`, `handleEmailChange`, `handleModalClose` | `submitHandler`, `onClickHandler` |
| Callback prop | `on<Target><Event>` | `onSubmit`, `onEmailChange`, `onClose` | `handleSubmit` as a prop name |
| Boolean state / prop / var | Auxiliary verb prefix (`is`, `has`, `can`, `should`) | `isLoading`, `hasPermission`, `canEdit`, `shouldRefetch` | `loading`, `flag`, `notDisabled` (avoid double negatives) |
| Setter / state pair | `[<noun>, set<Noun>]` | `[selectedId, setSelectedId]` | `[val, changeVal]` |
| Context & Provider | `<Domain>Context`, `<Domain>Provider`, `use<Domain>` | `AuthContext`, `AuthProvider`, `useAuth` | `Context1`, `getAuthContext` |
| Higher-Order Component | `with<Capability>` | `withAuthGuard` | `authWrapper` |
| Module-level constant | `UPPER_SNAKE_CASE` (for static config) | `MAX_UPLOAD_BYTES`, `DEFAULT_LOCALE` | `max_upload` |
| Enum (if used; prefer union types) | `PascalCase` member & type (or `UPPER_SNAKE_CASE` if repo convention) | `type OrderStatus = "pending" \| "paid"` | Mixing enum member styles |

## React-specific pitfalls to flag in reviews

1. **Non-hook `use*` functions:** Naming a pure utility `useFormatDate` tricks
   developers and `eslint-plugin-react-hooks` into treating it as a hook. Rename
   it to `formatDate`.
2. **Hook without `use` prefix:** Calling `useState`/`useEffect` inside a
   function named `fetchUserState` violates `react-hooks/rules-of-hooks`. Rename
   to `useUserState`.
3. **Lowercase component identifier:** `const myCard = () => <div />` cannot be
   rendered as `<myCard />`. Use `MyCard`.
4. **Prop vs. handler inversion:** Passing `handleClick` as a prop name instead
   of `onClick` blurs parent callback boundaries; keep `on*` for props and
   `handle*` for internal implementations.
5. **Barrel file (`index.ts`) over-use:** Prefer explicit filenames (`Button.tsx`
   or `button.tsx`) over deep chains of `index.tsx` files, which obscure stack
   traces, IDE search, and tree-shaking. Reserve `index.ts` for intentional
   package or feature public APIs when the project already uses that pattern.

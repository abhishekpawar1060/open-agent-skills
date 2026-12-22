# React Native and Expo naming conventions

Use this reference when naming or reviewing screens, Expo Router routes and
layouts, platform-specific component overrides, React Navigation types, and
native asset/hook modules.

## Hard rules vs. team conventions

- **Expo Router & Metro bundler requirements:**
  - `_layout.tsx`, `+not-found.tsx`, `+html.tsx`, and `+middleware.ts` (if
    used) are reserved Expo Router filenames inside `app/`.
  - Platform-specific file suffixes (`.ios.tsx`, `.android.tsx`, `.native.tsx`,
    `.web.tsx`) are resolved automatically by Metro. **Inside `app/`, every
    platform-specific route or layout file must have a default fallback sibling
    without the platform suffix** (e.g., `_layout.tsx` alongside
    `_layout.web.tsx`), or bundling fails.
  - Component and custom hook rules follow React (`PascalCase` components,
    `use*` hooks).
- **Team conventions:** Screen naming (`HomeScreen.tsx` vs `app/index.tsx`
  route-centric components), `PascalCase.tsx` vs `kebab-case.tsx` in
  `components/`, and directory layout (`src/` vs root `app/`).

## Expo Router file and folder conventions

| File / folder | Role in Expo Router | Example | Notes |
| --- | --- | --- | --- |
| `_layout.tsx` | Layout navigator (`Stack`, `Tabs`, `Drawer`, `Slot`) | `app/_layout.tsx`, `app/(tabs)/_layout.tsx` | Root `app/_layout.tsx` is required for providers & root navigator. |
| `index.tsx` | Default route for its directory (`/`) | `app/index.tsx`, `app/(tabs)/index.tsx` | Maps to parent segment path. |
| `<segment>.tsx` | Static route screen (`kebab-case`) | `app/order-history.tsx` | Maps to `/order-history`. |
| `[param].tsx` / `[...rest].tsx` | Dynamic / catch-all route | `app/orders/[orderId].tsx` | Matches Next.js-style param syntax. |
| `(group)/` | Route group (shared navigator without affecting URL) | `app/(auth)/sign-in.tsx`, `app/(tabs)/explore.tsx` | Avoid duplicate URL paths across groups. |
| `+not-found.tsx` | Unmatched deep-link / 404 screen | `app/+not-found.tsx` | Exact `+not-found` filename required. |
| `+html.tsx` | Custom HTML root document for static web export | `app/+html.tsx` | Web-only root wrapper. |
| `+native-intent.tsx` | Intercepts/rewrites incoming native deep links before route matching | `app/+native-intent.tsx` | Useful for legacy URL schemes or push-notification links. |
| `+middleware.ts` | Server middleware for web builds (`web.output: "server"`) | `app/+middleware.ts` | Runs before web routes and API endpoints. |
| `*.ios.tsx` / `*.android.tsx` / `*.native.tsx` / `*.web.tsx` | Platform override file | `MapView.ios.tsx`, `MapView.android.tsx`, `_layout.web.tsx` | Outside `app/`, omit fallback only if all target platforms are covered; inside `app/`, always include the non-suffixed fallback file. |

## Components, screens, and React Navigation (non-Expo Router)

| Artifact | Pattern | Examples | Notes |
| --- | --- | --- | --- |
| Screen component (React Navigation or `src/screens/`) | `<Name>Screen` (`PascalCase.tsx`) | `OrderDetailScreen.tsx`, `CheckoutScreen.tsx` | Clearly distinguishes full screens from reusable UI components. |
| Reusable UI component | `PascalCase.tsx` (or match repo `kebab-case.tsx`) | `PrimaryButton.tsx`, `OrderSummaryCard.tsx` | Same rules as React (`references/react.md`). |
| Custom hook | `use<Name>.ts` | `useKeyboardHeight.ts`, `usePushNotifications.ts` | Always starts with `use` + uppercase letter. |
| Navigation param list types | `<Navigator>ParamList` | `RootStackParamList`, `MainTabsParamList` | Standard React Navigation TypeScript convention. |
| Native module wrapper | `<Capability>Bridge.ts` or `use<Capability>.ts` | `biometrics.ts`, `useBiometrics.ts` | Avoid wrapping `NativeModules` in generic `nativeUtils.ts`. |
| Static assets (`assets/`) | `kebab-case` with `@2x` / `@3x` density suffixes | `empty-cart.png`, `empty-cart@2x.png`, `empty-cart@3x.png` | Metro/React Native require ASCII lowercase asset names without spaces for Android resource packaging. |

### Mobile-specific naming pitfalls

- **Android resource filename restrictions:** Image/asset names imported via
  `require()` or copied to Android `res/` must be lowercase `[a-z0-9_.-]`—avoid
  spaces, uppercase letters, or leading digits (`1-logo.png`, `HeroImage.png`)
  in asset filenames.
- **Duplicate tab/group routes:** Putting `index.tsx` in both `app/(tabs)/` and
  `app/(home)/` resolves both to `/` and causes route collisions.

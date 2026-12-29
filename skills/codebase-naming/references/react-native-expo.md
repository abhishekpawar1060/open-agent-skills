# React Native and Expo naming conventions

Use this reference when naming or reviewing screens, Expo Router routes and
layouts, platform-specific component overrides, React Navigation types, and
native asset/hook modules.

## Hard rules vs. team conventions

- **Expo Router & Metro bundler requirements:**
  - `_layout.tsx`, `+not-found.tsx`, `+html.tsx`, `+middleware.ts`, and
    the `+api.ts` suffix are reserved Expo Router names inside `app/`.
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
| `(group)/` | Route group (shared navigator without affecting URL) | `app/(auth)/sign-in.tsx`, `app/(tabs)/explore.tsx` | The same URL may exist in several groups; see pitfalls. |
| `+not-found.tsx` | Unmatched deep-link / 404 screen | `app/+not-found.tsx` | Exact `+not-found` filename required. |
| `+html.tsx` | Custom HTML root document for static web export | `app/+html.tsx` | Web-only root wrapper. |
| `+native-intent.tsx` | Intercepts/rewrites incoming native deep links before route matching | `app/+native-intent.tsx` | Useful for legacy URL schemes or push-notification links. |
| `<route>+api.ts` | API route exporting `GET`, `POST`, etc. | `app/orders/[orderId]+api.ts` -> `/orders/:orderId` | Not `route.ts`. No platform suffix allowed (`hello+api.web.ts` does not work). |
| `+middleware.ts` | Server middleware (`web.output: "server"`) | `app/+middleware.ts` | One file, at the app root only. Runs on HTTP requests, not on native or client-side navigation, so it cannot guard screens by itself. |
| `*.ios.tsx` / `*.android.tsx` / `*.native.tsx` / `*.web.tsx` | Platform override file | `MapView.ios.tsx`, `MapView.android.tsx`, `_layout.web.tsx` | Outside `app/`, omit fallback only if all target platforms are covered; inside `app/`, always include the non-suffixed fallback file. |

## Components, screens, and React Navigation (non-Expo Router)

| Artifact | Pattern | Examples | Notes |
| --- | --- | --- | --- |
| Screen component (React Navigation or `src/screens/`) | `<Name>Screen` (`PascalCase.tsx`) | `OrderDetailScreen.tsx`, `CheckoutScreen.tsx` | Clearly distinguishes full screens from reusable UI components. |
| Reusable UI component | `PascalCase.tsx` (or match repo `kebab-case.tsx`) | `PrimaryButton.tsx`, `OrderSummaryCard.tsx` | Same rules as React (`references/react.md`). |
| Custom hook | `use<Name>.ts` | `useKeyboardHeight.ts`, `usePushNotifications.ts` | Always starts with `use` + uppercase letter. |
| Navigation param list types | `<Navigator>ParamList` | `RootStackParamList`, `MainTabsParamList` | Standard React Navigation TypeScript convention. |
| Native module wrapper | `<capability>.ts`, or `use<Capability>.ts` when it exposes a hook | `biometrics.ts`, `useBiometrics.ts` | Avoid wrapping `NativeModules` in generic `nativeUtils.ts`. |
| Static assets (`assets/`) | `kebab-case` with `@2x` / `@3x` density suffixes | `empty-cart.png`, `empty-cart@2x.png`, `empty-cart@3x.png` | Team convention, not an Android requirement; match the repo. Files placed directly in Android `res/` follow a different rule (below). |

### Mobile-specific naming pitfalls

- **Bundled assets (`require`/`import`):** any casing builds, because React
  Native lowercases the path and strips everything except `[a-z0-9_]` for
  Android. Do not rename `HeroImage.png` or `1-logo.png` as "invalid". Avoid
  names in one folder that differ only by case, hyphen, or space
  (`empty-cart.png` and `emptycart.png` collide), and names with no ASCII
  letters or digits.
- **Files placed directly in `android/app/src/main/res/`** (notification icons,
  `raw/` sounds): lowercase `snake_case` only (`order_alert.wav`). A hyphen,
  space, or uppercase letter fails the Android build.
- **Same URL in several groups:** allowed and common for screens shared between
  tabs (`(home)/[user].tsx` and `(search)/[user].tsx`, or
  `(home,search)/[user].tsx`), unlike Next.js. Flag it only when unintended: a
  reload or deep link renders the first group alphabetically, and
  `/(search)/alice` targets one group explicitly.
- **Reserved route names:** do not name top-level routes `assets`, `manifest`, or
  `inspector`, or use the `_expo`, `_flight`, or `expo-dev-plugins` prefixes;
  Metro or Expo Router intercepts the URL and the screen silently never loads.
  Use `media.tsx` instead of `assets.tsx`. Avoid `public` when the project has a
  `public/` directory. `app/_sitemap.tsx` replaces the built-in sitemap, so
  create it only if you intend that.

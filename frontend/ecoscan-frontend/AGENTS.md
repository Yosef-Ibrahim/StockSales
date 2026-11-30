# Expo HAS CHANGED

Read the exact versioned docs at https://docs.expo.dev/versions/v56.0.0/ before writing any code.

---

# AGENTS.md — Frontend (`frontend/ecoscan-frontend`)

Read the root [`../../AGENTS.md`](../../AGENTS.md) first. This file covers the Expo/React Native app.

## 1. Versions — verify before using APIs from memory

| Package | Version |
|---|---|
| Expo SDK | `~56.0.12` |
| React Native | `0.85.3` |
| React / React DOM | `19.2.3` |
| Expo Router | `~56.2.11` |
| TypeScript | `~6.0.3` (strict) |
| Reanimated | `4.3.1` |
| react-native-svg | `15.15.4` |

Expo SDK 56, React 19 and RN 0.85 are newer than most model training data. When in doubt,
open the versioned docs above instead of guessing. `app.json` enables `typedRoutes` and
`reactCompiler`, so new routes affect generated types.

## 2. Layout

```
src/
├── app/                       ← Expo Router routes
│   ├── _layout.tsx            ← auth/session guard + Stack
│   ├── (tabs)/_layout.tsx     ← renders custom AppTabs
│   ├── (tabs)/index.tsx       ← Home
│   ├── (tabs)/search.tsx
│   ├── (tabs)/farm.tsx
│   ├── (tabs)/planner.tsx
│   ├── (tabs)/passport.tsx
│   ├── (tabs)/squads.tsx
│   ├── (tabs)/profile/index.tsx
│   ├── scan.tsx  results.tsx  redemption.tsx
│   ├── login.tsx signup.tsx forgot-password.tsx
│   ├── friends.tsx
│   ├── chat/index.tsx  chat/[id].tsx
│   └── farm/[userId].tsx      ← public farm view
├── screens/                   ← large composition components (home, farm, squads)
├── components/                ← shared UI (hero, top-nav, service-grid, ...)
├── services/
│   ├── api.ts                 ← EcoScanAPI + all response interfaces
│   ├── authStorage.ts         ← token/user persistence (AsyncStorage / localStorage)
│   ├── coinEvents.ts          ← global "coins_changed" emitter
│   └── promoStorage.ts
├── theme/colors.ts            ← the brand palette + font names
├── constants/theme.ts         ← template defaults (NOT brand UI)
├── hooks/
└── data/mockOffers.ts
```

`CLAUDE.md` just references this file.

## 3. Navigation rules

- File-based routes. A new file under `src/app/` becomes a route.
- The bottom bar is **custom** in `src/components/app-tabs.tsx` (`Slot` + animated bar), not
  Expo Router's `<Tabs>`. To add a tab, edit `TABS`; to hide the bar on a flow, add the path
  to `HIDE_ON`. The bar caches `Dimensions.get("window")` at module scope.
- Root `_layout.tsx`:
  - `AUTH_SCREENS = ["login", "signup", "forgot-password"]`.
  - On each segment change it checks `AuthStorage.getToken()` and calls
    `EcoScanAPI.validateSession(token)`; failures redirect to `/login`.
  - It also mounts `AnimatedSplashOverlay` and a global `OffersSticker`.
  - It imports `ThemeProvider` from `expo-router`. That is existing behavior; don't "fix" it
    unless you are intentionally refactoring theming.
- Full-screen flows (`scan`, `results`, `redemption`) hide the tab bar.
- With typed routes, `router.push("/search")` usually narrows fine; for dynamic or newly added
  routes you may need `router.push("/route" as any)` as the existing code does.
- Use `useRouter`, `usePathname`, `useSegments` from `expo-router`. Do not add React Navigation
  navigators directly.

## 4. API layer

- All backend calls live in `src/services/api.ts` on the `EcoScanAPI` object, together with
  exported TypeScript interfaces. **Add a method + interfaces there instead of calling
  `fetch` from a screen.** (Some legacy screens still call `fetch` directly; don't copy that.)
- `BASE_URL` is computed in `getBaseUrl()`:
  - web → `http://<window.location.hostname>:4000/api`
  - native → Expo `Constants.expoConfig.hostUri` IP on port 4000
  - fallbacks → `10.0.2.2` (Android emulator) or a hardcoded LAN IP
- Return parsed JSON and throw `Error(data.error || friendlyMessage)` on failure.
- Mutating coin operations call `emitCoinsChanged()` so screens refresh balances.
- Auth token: `AuthStorage.getToken()` / `getUser()` / `saveUser()`. Most requests do **not**
  send `Authorization`; only `validateSession` does. Don't silently add a global auth header —
  it would break against the current backend expectations.
- Screens resolve the current user with `AuthStorage.getUser()` and fall back to user id `1`
  for demo data. Keep that fallback.
- Images are sent as base64 strings in JSON (`image_base64`, sometimes `image_base_64`).

## 5. Styling & design language

- Use the brand palette from `@/theme/colors`:
  - `bgPrimary #0d1f17`, `bgCard #142b21`, `bgCardElevated #1b3328`, `bgSection #0a1812`
  - `gold #e8c46a`, `goldDark #c9a44f`, `sage #8fa888`, `sageLight #a8c2a0`
  - `textPrimary #f5f3ea`, `textSecondary #b8c2ba`, `textMuted #76847a`
  - `tierA #7fb069`, `tierB #e8c46a`, `tierC #d9764a`, `border #26392f`
- `@/constants/theme` (black/white template colors, spacing, `MaxContentWidth`) is scaffolding.
  Do not use it for brand surfaces.
- `StyleSheet.create` only; no Tailwind/NativeWind. The single `global.css` exists for web
  font variables and is imported by `constants/theme.ts`.
- Typography: Playfair Display via `@expo-google-fonts/playfair-display`, loaded with
  `useFonts` in each screen that uses it, with a blank/loading guard. Keep that pattern.
- Icons: `Ionicons` from `@expo/vector-icons`.
- Aesthetic: dark forest background, warm gold CTAs, rounded cards, serif headings, restrained
  shadows, generous spacing. Match the nearest screen rather than inventing a new visual style.
- Reuse existing components before adding new ones (`page-header`, `BackButton`, `stats-row`,
  `impact-banner`, `hero`, `service-grid`, `top-nav`, `ComingSoonModal`, `hint-row`, etc.).

## 6. Component / naming conventions

- Naming is mixed: PascalCase (`BackButton.tsx`, `ComingSoonModal.tsx`) and kebab-case
  (`hero.tsx`, `top-nav.tsx`). Follow the folder's local pattern; do not mass-rename.
- Default exports for screens/components, named exports for services/hooks.
- Some components have platform variants (`animated-icon.tsx` + `animated-icon.web.tsx`,
  `use-color-scheme.ts` + `.web.ts`). Use that convention when a web implementation truly
  differs; otherwise write one cross-platform component.
- Hooks live in `src/hooks/`; shared data in `src/data/`; services in `src/services/`.

## 7. Types & lint

- `tsconfig.json` extends `expo/tsconfig.base` with `strict: true`; `@/*` → `src/*`.
- Use `@/...` imports, not long relative paths.
- `npm run lint` = `expo lint` (eslint-config-expo). It must stay clean.
- `npx tsc --noEmit` is a useful extra check; there is no dedicated typecheck script.
- Avoid `any` where a real interface exists; the API file already defines most response types.
- Keep `React` imports minimal; React 19 + React Compiler are enabled.

## 8. Platform notes

- Web is a first-class target (`npm run web`); test it when touching layout, fonts, storage or
  the tab bar.
- Persist auth with `AuthStorage`; it uses `localStorage` on web and AsyncStorage on native.
  Never access `window`/`localStorage` outside a web guard.
- Camera/gallery use `expo-camera` and `expo-image-picker`; request permissions before capture.
- Safe areas: use `SafeAreaView` from `react-native-safe-area-context` and/or
  `useSafeAreaInsets`; the custom tab bar already pads for insets.
- Animations use `Animated` (existing) or Reanimated 4. Follow the file you are editing.

## 9. Gotchas / stale docs

1. The frontend `README.md` lists files that no longer exist (`app-tabs.web.tsx`, top-level
   `passport.tsx`, `advice.tsx`, `quiz.tsx`, `explore.tsx`). Trust the filesystem.
2. There is no `explore` tab; current tabs are Home, Search, Scan (FAB), Farm, Profile.
3. `src/app/(tabs)/passport.tsx`, `planner.tsx`, `squads.tsx` exist even though the root
   roadmap talks about a separate B2B dashboard — that dashboard is not built.
4. `src/app/(tabs)/profile/index.tsx` is a directory route, so profile sub-routes would live
   under `profile/`.
5. `scene` uses `AuthStorage.getUser()?.id || 1`; if you add real auth scoping, update every
   screen that hardcodes the fallback.
6. The root `README.md` and `ECOSCAN-LLM-SYSTEM.md` describe features (RAG chat, ML
   recommendations, supplier side) that are **not** in this app. Do not add UI for them
   assuming the backend exists.
7. `app.json` splash background is still the default blue (`#208AEF`) while the app is dark
   green; changing it is cosmetic — confirm before touching branding assets.

## 10. Frontend checklist

- [ ] Route is under `src/app/`; tab-bar visibility and navigation updated if needed.
- [ ] API call added to `EcoScanAPI` with interfaces; no new hardcoded base URL.
- [ ] Brand palette from `@/theme/colors`; StyleSheet; existing components reused.
- [ ] Async state has loading, empty and error handling (match neighboring screens).
- [ ] Web + native paths considered (storage, `window`, permissions).
- [ ] `npm run lint` passes; no new `tsc` errors.
- [ ] No secrets, no fake backend assumptions, no unbuilt feature UI.

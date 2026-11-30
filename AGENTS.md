# AGENTS.md — EcoScan

Guidance for AI coding agents (and humans) working in this repository.
Read this file first, then the nearest nested `AGENTS.md` for the area you are touching.

| Area | Nested guide |
|---|---|
| Node/Express API | [`backend/AGENTS.md`](backend/AGENTS.md) |
| Expo / React Native app | [`frontend/ecoscan-frontend/AGENTS.md`](frontend/ecoscan-frontend/AGENTS.md) |

---

## 1. What this repository actually is

**EcoScan** is a gamified mobile app that scans a product (photo), estimates its carbon
footprint, suggests localized Egyptian eco-alternatives, and rewards the user with eco-coins,
streaks, challenges, squads, chat, and a virtual farm that maps to real tree planting.

Two applications are implemented:

1. **`backend/`** — a Node.js/Express REST API backed by SQLite, with Groq/Gemini AI calls
   for product vision, eco advice, receipts, planners, quizzes and coach summaries.
2. **`frontend/ecoscan-frontend/`** — an Expo SDK 56 / React Native / TypeScript app
   (iOS, Android and web) using Expo Router.

> ⚠️ **The root `README.md` is partly aspirational.** It describes a future "EcoScan Pro"
> dual-sided platform with `ml/`, `agents/`, `dashboard/`, `data/`, `infra/`, MLflow and Azure.
> **Those directories and services do not exist yet.** Do not pretend they do, do not import
> from them, and do not create them unless the user explicitly asks for that roadmap work.
> The workspace contains only `backend/` and `frontend/`.

### Runtime flow (what is really wired today)

```
Expo app (Metro :8081)
  └── EcoScanAPI  (src/services/api.ts)
        └── HTTP JSON → Express :4000
              ├── /api/* routers          (backend/src/routes/*.js)
              ├── db helpers run/get/all  (backend/src/db.js → backend/data/ecoscan.db)
              └── services/ai.js          → api_rotator.js → Groq / Gemini
```

The app resolves the backend host dynamically: web uses `window.location.hostname:4000`,
native uses the Expo `hostUri` IP, and falls back to `10.0.2.2` / a hardcoded LAN IP.

---

## 2. Repository map

```
graduation project/
├── AGENTS.md                     ← you are here (repo-wide rules)
├── README.md                     ← product vision + roadmap (partly unbuilt)
├── ECOSCAN-LLM-SYSTEM.md         ← accurate-ish system/handbook for the current MVP
├── run.bat                       ← starts backend + Expo in two Windows terminals
├── backend/
│   ├── AGENTS.md
│   ├── README.md                 ← backend setup + endpoint reference
│   ├── ARCHITECTURE_GUIDE.md     ← schema, prompts, gamification math
│   ├── API_SETUP_GUIDE.md        ← key pools + rotation
│   ├── IMPLEMENTATION_PLAN.md
│   ├── quests.md                 ← hackathon backlog (historical)
│   ├── package.json
│   ├── data/ecoscan.db           ← generated SQLite DB (git-ignored)
│   └── src/
│       ├── index.js              ← Express entry, mounts every router
│       ├── db.js                 ← schema + init() + async helpers
│       ├── database.js           ← LEGACY, unused (do not import)
│       ├── seed.js               ← main demo seed (`npm run seed`)
│       ├── seed-journey.js       ← 30-day lesson seed (`npm run seed:journey`)
│       ├── test_endpoints.js     ← 18-check HTTP smoke suite
│       ├── test_social.js
│       ├── routes/               ← auth, scan, ocr, user, farm, search, coach, ...
│       ├── services/             ← ai.js, api_rotator.js, receiptOcr.js
│       └── middleware/authMiddleware.js
└── frontend/
    └── ecoscan-frontend/
        ├── AGENTS.md             ← Expo-specific rules (read before editing)
        ├── CLAUDE.md             ← just references AGENTS.md
        ├── app.json              ← Expo config (SDK 56, typed routes, React Compiler)
        ├── package.json
        ├── tsconfig.json         ← strict TS, `@/*` → `./src/*`
        └── src/
            ├── app/              ← Expo Router routes (file-based)
            ├── screens/          ← large screen compositions
            ├── components/       ← reusable UI
            ├── services/         ← api.ts, authStorage.ts, coinEvents.ts
            ├── theme/colors.ts   ← brand palette + fonts
            ├── constants/theme.ts← template defaults (NOT the brand palette)
            ├── hooks/
            └── data/
```

Do **not** create a root `agents/` directory for agent instructions: the roadmap already
reserves `agents/` for the future AutoGen/LangGraph pipeline. Agent guidance belongs in
`AGENTS.md` files.

---

## 3. Commands (Windows / PowerShell)

There is **no `package.json` at the repo root** (the root `package-lock.json` is stray), and
`frontend/` itself also has only a `package-lock.json`. Never run `npm install` / `npm test`
at the repo root or in `frontend/`; only install inside `backend/` and
`frontend/ecoscan-frontend/`.

### Backend

```powershell
cd backend
npm install
Copy-Item .env.example .env   # .env.example is currently missing — create .env manually
npm run seed                  # creates backend/data/ecoscan.db + demo users/products
npm run dev                   # nodemon on http://localhost:4000
npm start                     # production start
npm run seed:journey          # seed the 30-day Eco Journey lessons

# smoke tests (server must already be running)
node src/test_endpoints.js
node src/test_social.js
```

There is no `npm test` script. `test_endpoints.js` is a plain HTTP script, not a framework.

### Frontend

```powershell
cd frontend/ecoscan-frontend
npm install
npm start          # Expo dev server / QR code
npm run web
npm run android
npm run ios
npm run lint       # eslint-config-expo
npx tsc --noEmit   # useful type check (no dedicated script)
```

### Everything

```powershell
.\run.bat          # opens two terminals: backend `npm run dev` + frontend `npm start`
```

---

## 4. Environment & secrets

Backend `.env` (git-ignored):

```env
PORT=4000
JWT_SECRET=replace_with_a_long_random_string
GEMINI_API_KEY=...
GROQ_API_KEY=...
# optional
GEMINI_MODEL=gemini-1.5-flash
GROQ_MODEL=llama-3.3-70b-versatile
AWS_REGION=us-east-1                 # receipt OCR via Textract
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
```

Rules:

- **Never commit `.env`** or paste real keys into source, docs, tests, logs, or chat output.
- `backend/src/seed.js` currently contains **hardcoded Groq keys**. This is a known security
  debt. Do not add more keys there; if you touch seeding, prefer `process.env` and a
  `seed-keys` script. Do not print full keys in logs (existing code prints a 10-char prefix).
- `.env.example` is referenced by docs but does not exist. Create it if needed; never commit a
  populated `.env`.
- The SQLite file `backend/data/ecoscan.db` is generated and git-ignored. Delete + reseed if
  the schema diverges.
- `.gitignore` excludes `node_modules/`, `*.db`, `.env`, build output, ML artifacts, and
  `doc_content.txt`.

Demo accounts after `npm run seed` (password for all: `password123`):
`samah@example.com` (usually id 1 on a fresh DB), `mariam@example.com`, `ahmed@example.com`,
`nour@example.com`.

---

## 5. Core domain rules (do not silently change these)

These values are encoded in multiple places. If a task requires changing one, search for all
usages and update them consistently:

| Rule | Value | Where |
|---|---|---|
| Carbon tiers | `A` ≤ 1 kg, `B` ≤ 4 kg, else `C` | `backend/src/routes/scan.js`, `services/ai.js`, receipt prompts |
| Coin award per scan | `1 + floor(min(5, carbon_kg))` | `backend/src/routes/user.js` |
| Streak | same day = no increment; +1 day = increment; missed day = reset | `routes/user.js`, `ARCHITECTURE_GUIDE.md` |
| Sapling conversion | 1 sapling per 10 coins; 5 saplings = 1 tree | `ARCHITECTURE_GUIDE.md`, `routes/farm.js` |
| Tree growth | sapling → young → mature; costs vary by endpoint | `routes/farm.js` |
| Eco ID | `ECO-<userId>` | `routes/social.js` |
| Affiliate stub | exactly one alternative may have `sponsored: true` | AI prompts in `services/ai.js` |
| Localization | suggestions must be Egyptian/Arab-market brands and food | all AI prompts |

Carbon estimates are **estimates**, not verified science. Keep the `data_source` /
`confidence_badge` distinction (`API-verified` vs `AI-estimated`) when returning scan data.

---

## 6. Cross-cutting conventions

### API contract

- All routes are mounted under `/api/` in `backend/src/index.js`.
- Successful responses are plain JSON objects. Errors use `res.status(4xx/5xx).json({ error: 'snake_case_code' })`.
- Most endpoints accept `userId` as a **query param** (`?userId=1`) or body field, defaulting
  to `1`. There is no user scoping by JWT on those endpoints.
- `authMiddleware` is applied **only** to `GET /api/auth/session`. Do not assume a route is
  protected. If you add auth, you must also update the frontend to send
  `Authorization: Bearer <token>` — the frontend currently does not attach tokens to most calls.
- Request body limit is `10mb` because images are sent as base64.
- CORS is fully open (`cors()`), which is intentional for local LAN device testing.
- Timestamps are SQLite `datetime('now')` strings (UTC, `YYYY-MM-DD HH:MM:SS`).

### Backend style

- CommonJS (`require` / `module.exports`), not ESM.
- Express 5 is installed (`express@5.2.1`), though most code is Express-4 style.
- DB access goes through the promise helpers `run`, `get`, `all` from `../db` — never use the
  raw `sqlite3` handle in routes.
- Keep the existing fallback-first pattern: AI failures must return a deterministic mock so
  demos never crash.
- Some files contain Arabic comments (notably `routes/scan.js`, `routes/auth.js`). Match the
  surrounding language when editing those blocks; do not mass-translate or reformat.

### Frontend style

- TypeScript strict mode. Prefer typed API responses from `src/services/api.ts`.
- Brand colors come from `@/theme/colors` (`bgPrimary #0d1f17`, `gold #e8c46a`,
  `tierA/B/C`). `@/constants/theme` holds template defaults — do not use it for brand UI.
- Styling is `StyleSheet.create` + `View`/`Text`; there is no Tailwind/NativeWind.
- Fonts: Playfair Display (`PlayfairDisplay_700Bold` / `_400Regular`) loaded per screen with
  `useFonts`; keep the existing loading guard.
- Icons: `@expo/vector-icons` `Ionicons`.
- Path alias `@/*` maps to `src/*`. Use it instead of deep relative imports.
- Navigation is Expo Router file-based routing. The bottom bar is a **custom** component
  (`src/components/app-tabs.tsx`), not Expo Router's `Tabs`.
- Keep the dark-forest premium aesthetic: deep green backgrounds, warm gold CTAs, serif
  headings, generous spacing.
- Web and native differ; use `.web.tsx` variants only when necessary (there is no
  `app-tabs.web.tsx` despite the frontend README claiming one).

### Adding a feature end-to-end

1. **Backend**: create/extend a router in `backend/src/routes/`, mount it in `src/index.js`.
2. **DB**: add the table inside `init()` in `backend/src/db.js` using
   `CREATE TABLE IF NOT EXISTS`, plus a `PRAGMA table_info` migration guard for new columns.
3. **Frontend API**: add the method and response interfaces in `src/services/api.ts`
   (`EcoScanAPI`) — screens should not invent their own base URL.
4. **UI**: add a route under `src/app/` (or a component/screen), wire navigation in
   `app-tabs.tsx` / `_layout.tsx` if it is a top-level screen.
5. **Seed** demo data in `seed.js` if the feature needs content for the demo.
6. **Docs**: update the relevant guide when endpoints, schema or prompts change.

---

## 7. Testing & verification

There is no unit-test framework. Before claiming a change works:

- Backend: start the server, then run `node src/test_endpoints.js` (and
  `node src/test_social.js` for social/chat). Add new checks to these scripts when adding
  endpoints. Verify the DB file was created and seed ran.
- Frontend: `npm run lint` must pass; `npx tsc --noEmit` should not add new errors. Smoke-test
  the affected screen on web (`npm run web`) or Expo Go when possible.
- AI-dependent paths: test with no API keys to confirm the mock fallback still works, then
  with a key if available. Never make a demo path depend on a live quota.
- Do not commit generated DB files, `.expo/`, `node_modules/`, or build output.

---

## 8. Known inconsistencies / gotchas

These are real and have bitten contributors:

1. **Root README ≠ code.** `ml/`, `agents/`, `dashboard/`, `data/`, `infra/`, MLflow, Azure
   are planned only.
2. **`backend/src/database.js` is legacy.** It opens `backend/database.sqlite` with a different
   schema and is not imported by the server. Do not use it; extend `db.js`.
3. **Two routers share `/api/scan`.** `scan.js` handles `POST /` and `ocr.js` handles
   `POST /receipt`; both are mounted at `/api/scan` in `index.js`.
4. **Docs drift.** `ECOSCAN-LLM-SYSTEM.md` lists `/api/passport/summary`, but the real route is
   `GET /api/passport/impact`. The frontend README lists files that no longer exist
   (`app-tabs.web.tsx`, top-level `passport.tsx`, `advice.tsx`, `quiz.tsx`). Trust the source
   files over the docs, and fix docs when you touch those areas.
5. **Auth is mostly cosmetic.** Only `/api/auth/session` validates JWT. Other endpoints accept
   any `userId`. Do not "fix" this piecemeal without updating the frontend and tests.
6. **`userId` fallback is `1`** in many screens (`AuthStorage.getUser()?.id || 1`). On a fresh
   seeded DB, user 1 is usually Samah — but never rely on that when writing real logic.
7. **`query` string interpolation** is used in some AI prompts and `userId` is parsed with
   `parseInt`; validate new inputs (zod is installed but barely used).
8. **`app.json` enables `typedRoutes` and `reactCompiler`.** Adding routes may require
   regenerating types via the dev server; `router.push` sometimes needs `as any`.
9. **Expo SDK 56** is newer than most training data. Read the versioned docs before writing
   RN/Expo code (see the frontend `AGENTS.md`).
10. **Images are base64 in JSON**, not multipart. Keep the `image_base64` / `image_base_64`
    compatibility when editing clients.

---

## 9. Working agreement for agents

- **Investigate before editing.** Use the actual source; do not infer routes, tables or
  components from the roadmap README.
- **Keep diffs scoped.** Do not reformat untouched files, rename APIs, “modernize” to ESM, or
  upgrade dependencies unless asked.
- **Preserve user work.** Check `git status` first; the working tree may contain uncommitted
  user changes (for example `README.md`). Leave unrelated edits alone.
- **No new dependencies** without a clear need and user approval. Prefer the existing stack
  (fetch, StyleSheet, sqlite3 helpers, Ionicons).
- **Never ship secrets.** Do not add API keys, tokens, `.env` files or database dumps.
- **Keep the demo resilient.** Every AI or OCR path needs a deterministic fallback.
- **Be explicit about what you verified.** If you could not run a server/device test, say so.
- **Update this file** when you introduce a new top-level area, command, or hard invariant.

### Definition of done

- [ ] Change matches the surrounding code style and folder placement.
- [ ] Backend starts, `node src/test_endpoints.js` passes (if backend changed).
- [ ] `npm run lint` passes (if frontend changed); no new type errors.
- [ ] AI paths degrade to mocks when keys/quota are unavailable.
- [ ] No secrets, DB files, or build artifacts staged.
- [ ] Relevant doc (`README`, `ARCHITECTURE_GUIDE`, `ECOSCAN-LLM-SYSTEM`, or a nested
      `AGENTS.md`) updated if contracts changed.

# EcoScan — AI Context Pack

> Primary context document for ChatGPT / OpenCode agents working on this repo.
> It describes the **implemented MVP**, not the aspirational "EcoScan Pro" vision in `README.md`.
> Full detail: [`EcoScan-Project-Report.md`](./EcoScan-Project-Report.md).

---

## 1. Project overview & core journey

**EcoScan** is a gamified consumer carbon-footprint app for the Egyptian market (DEPI graduation project). The user photographs a grocery product or receipt, AI estimates its kg CO₂e, the app grades it **A/B/C**, suggests greener local alternatives, and awards **Eco Coins**.

Core loop:
**Scan → earn Eco Coins → invest in a virtual farm (plant trees) → compete in squads + weekly challenges → track impact in the Carbon Passport → redeem coins as vouchers / charity donations.**

Secondary flows: AI Daily Planner (choice-based tasks), 30-day Eco Journey (daily lesson + 1 MCQ), friends & notifications, direct/squad chat, AI product search, receipt OCR, eco coach tips.

Target users are Egyptian shoppers; UI copy is English, demo script is Egyptian Arabic (`presentation-script.md`).

---

## 2. Technology stack

**Backend** (`backend/`, port **4000**)
- Node.js + **Express**, `cors`, `morgan`, `dotenv`.
- **SQLite** via the `sqlite3` package; DB file `backend/data/ecoscan.db` (git-ignored, created on boot).
- `bcryptjs` (10 rounds), `jsonwebtoken` (7-day token, payload `{ userId }`), `express-rate-limit` (auth routes only), `zod` (installed, barely used).
- `@google/generative-ai` (Gemini fallback), `@aws-sdk/client-textract` (receipt fallback).
- Scripts: `npm start`, `npm run dev`, `npm run seed`, `npm run seed:journey`.

**Frontend** (`frontend/ecoscan-frontend/`)
- **Expo SDK 56**, React Native **0.85.3**, React 19.2.3, **expo-router ~56.2** (file-based routing), TypeScript (`@/*` → `src/*`).
- expo-camera, expo-image-picker, expo-image, expo-font, expo-splash-screen, expo-glass-effect, expo-symbols.
- `react-native-svg` (isometric farm), `reanimated`, `gesture-handler`, `AsyncStorage`, Ionicons, Playfair Display fonts.
- Theme: dark forest (`#0d1f17` bg, `#142b21` card, gold `#e8c46a`, sage `#8fa888`), tiers A `#7fb069` / B `#e8c46a` / C `#d9764a`.

**Run:** `run.bat`, or start backend then `npm start` in the Expo app. No Docker, no CI, no test runner.

---

## 3. Architecture

**Backend**
- Entry: `backend/src/index.js` — mounts all routers under `/api/*`, `express.json({ limit: '10mb' })` for base64 images, listens on `0.0.0.0:4000`.
- **`backend/src/db.js` is the authoritative schema and data layer** (`run/get/all/init`). It also performs defensive `ALTER TABLE ADD COLUMN` migrations in try/catch.
- ⚠ `backend/src/database.js` is **dead legacy code with a different schema** — never use it.
- `middleware/authMiddleware.js` verifies `Bearer` JWT and sets `req.user`.
- `services/`: `ai.js` (all AI), `api_rotator.js` (key pools), `receiptOcr.js` (receipt pipeline).

**Frontend**
- Entry: `src/app/_layout.tsx` — splash + auth gate (token → `validateSession` → redirect to `/login` on failure), global `OffersSticker`.
- Tabs (`src/components/app-tabs.tsx`): **Home, Search, Scan (FAB), Farm, Profile**. Hidden routes: login, signup, forgot-password, scan.
- Screens live in `src/app/` (router) with large implementations in `src/screens/` (`farm-screen.tsx` ~57 KB, `squads-screen.tsx` ~27 KB) or inline (`planner.tsx` ~42 KB, `results.tsx` ~40 KB, `profile/index.tsx` ~32 KB).
- `src/services/api.ts` = typed API client; `authStorage.ts` (localStorage on web, AsyncStorage on native); `coinEvents.ts` (pub/sub for coin refresh); `promoStorage.ts` (sticker state).
- Backend URL is derived from `window.location.hostname` (web) or Expo `hostUri` IP (native); fallbacks `10.0.2.2` / a hard-coded LAN IP.

---

## 4. Database & API structure

**Database (SQLite, snake_case columns):** `products`, `users`, `scans`, `challenges`, `challenge_progress`, `user_challenges`, `vision_apis`, `reasoning_apis`, `advice_apis`, `squads`, `squad_members`, `planted_trees`, `user_upgrades`, `planner_logs`, `user_streaks` (unique user+date), `user_subscriptions` (unused), `friendships`, `notifications`, `conversations`, `conversation_participants`, `messages`, `daily_advice` / `daily_advice_streaks` / `quiz_sessions` (declared, **unused**), `eco_journey_lessons`, `eco_journey_progress`, `eco_journey_stats`.

**API** — all routes under `/api`, JSON, errors as `{ error: 'snake_case_code' }`:

| Prefix | Router | Endpoints |
|---|---|---|
| `/api/auth` | `auth.js` | `POST /signup`, `/login`, `/logout`, `/forgot-password`, `/reset-password`; `GET /session` (**only JWT-guarded route**) |
| `/api/scan` | `scan.js` + `ocr.js` | `POST /` (image/base64/barcode → product + carbon + tier + advice), `POST /receipt` |
| `/api/user` | `user.js` | `GET /streak`, `POST /scan-success`, `POST /eco-coins` |
| `/api/farm` | `farm.js` | `GET /state`, `POST /plant`, `/upgrade`, `/upgrade-tree` |
| `/api/squads` | `leaderboard.js` | `POST /create`, `/join`, `/leave`, `/add-member`; `GET /my-squad`, `/leaderboard` |
| `/api/challenge` | `challenge.js` | `GET /current`, `/progress`; `POST /progress`, `/confirm-increment` |
| `/api/planner` | `planner.js` | `POST /generate`, `/complete`, `/generate-dynamic-question` |
| `/api/journey` | `advice.js` | `GET /progress`, `/lesson/:day`; `POST /submit` |
| `/api/passport` | `passport.js` | `GET /impact` (scanner/planner/farm breakdown + equivalents) |
| `/api/social` | `social.js` | `GET /search`, `/friends`, `/notifications`; `POST /friend-request`, `/friend-respond`, `/mark-read`, `/squad-invite`, `/squad-respond` |
| `/api/chat` | `chat.js` | `GET /conversations`, `/conversations/:id/messages`; `POST /conversations/direct`, `/conversations/:id/messages`, `/messages/:id/reaction`, `/conversations/squad/:squadId`; `DELETE /messages/:id` |
| `/api/search` | `search.js` | `GET /?q=` (DB first, then AI) |
| `/api/redemption` | `redemption.js` | `POST /donate` |
| `/api/coach` | `coach.js` | `GET /recommendations` |

**Critical convention:** nearly every endpoint reads `userId` from **query or body, default `1`** — there is no auth enforcement.

---

## 5. AI providers & fallbacks

- **Primary: Groq.** Chat `llama-3.3-70b-versatile`; vision `llama-3.2-11b-vision-preview` / `llama-3.2-90b-vision-preview` (model name stored per key in DB).
- **Key rotation:** `services/api_rotator.js` picks the next unused key from `vision_apis` / `reasoning_apis` / `advice_apis`, marks it used, resets pools every 24 h, retries across keys.
- **Fallback 1: Gemini** (`@google/generative-ai`) via `GEMINI_API_KEY` / `GOOGLE_API_KEY` where wired.
- **Fallback 2: AWS Textract** for receipts when Groq vision fails (`AWS_*` env vars).
- **Fallback 3: deterministic mocks** — every AI call has a local fallback (`getFallbackProduct()`, hard-coded Egyptian planner tasks, coach text). **Demos must never depend on network.**
- Helpers: `identifyProduct`, `structuredProductIdentify`, `getEcoTwinAdvice`, `getHistoryCoachAdvice`, `searchProductByName`, `extractJson` (tolerant JSON parsing).
- All prompts demand **valid JSON only**, realistic kg CO₂e, and Egypt-specific alternatives (local vs imported).
- Journey lessons are **seeded content**, not generated at runtime.

---

## 6. Gamification rules (business logic)

| Rule | Value |
|---|---|
| Tier | **A ≤ 1 kg**, **B ≤ 4 kg**, **C > 4 kg** CO₂e |
| Scan coins | `1 + floor(min(5, carbon_kg))` → 1–6 |
| Streak | consecutive distinct days in `user_streaks` anchored to today/yesterday |
| Saplings | `floor(eco_coins / 10)` |
| Plant tree | **30 coins**; stages `sapling → young → mature` |
| Farm tiers | ≤20 kg "Green Pioneer", ≤50 kg "Eco Aware", else "Carbon Heavy" |
| Planner coins | baseline **0** / moderate **3** / best **6** per task |
| Journey coins | 2–5 per lesson, correct answer only, once per day |
| Insight chain | consecutive correct journey answers; best chain persisted |
| Weekly challenge | seeded "Local Hero": 7 Egyptian-made scans → 15 coins |
| Donation | 25 EGP → 1 tree + certificate |
| Squad points | every coin earned also adds to `squad_members.points` |

Demo data: 4 seed users, 200 products, ~14 days of scan history, squads, notifications, chat, 30 journey lessons. **Credentials live only in the seed script; never copy them into docs, code, or prompts.**

---

## 7. Critical security issues & limitations

1. **API keys are committed in plaintext** in `backend/src/seed.js` (and therefore in git history). They must be revoked and moved to `.env`. **Never print or reuse them.**
2. **Auth is decorative** — only `GET /api/auth/session` validates the JWT; all other routes trust client-supplied `userId`. Any user can act as any other.
3. **Client-controlled economy** — `/farm/plant`, `/farm/upgrade`, `/farm/upgrade-tree`, `/redemption/donate` accept `cost`/`amount` from the request body, so coins/prices can be forged. Challenge progress and squad points are also client-triggerable.
4. **Weak JWT secret fallback** (`ecoscan_default_secret_key_123` if `JWT_SECRET` is unset).
5. **Password reset is mocked** (reset link only logged to the server console); no token expiry or single-use invalidation.
6. **Wide-open CORS** and no rate limiting outside `/api/auth`; `express.json` accepts 10 MB payloads.
7. **No input validation** in practice despite `zod` being installed.
8. **Tokens stored in AsyncStorage/localStorage** (not secure storage), no refresh or expiry handling.
9. **No tests, CI, linter, or migration framework**; SQLite schema is mutated by ad-hoc `ALTER TABLE` guards.
10. **Duplicated, hard-coded API base URLs** in 4 screens break on physical devices.
11. **`zod`, `daily_advice*`, `quiz_sessions`, `user_subscriptions`, `email_verified` are unused** — do not assume they work.
12. **Docs drift:** `ECOSCAN-LLM-SYSTEM.md` describes a daily-advice/quiz API that does not exist; `quests.md` is historical.

---

## 8. Implemented vs planned

**Implemented (working code)**
- Product scan via camera/gallery → AI estimate → tier, advice, alternatives; DB lookup by barcode/name.
- Receipt scan (Groq vision → Textract → mock).
- Eco Coins, streaks, scan history, wallet endpoints.
- Virtual farm: SVG isometric grid, plant/upgrade trees, badges, other users' farms.
- Squads: create/join/leave, invite codes, add members, leaderboard, squad points.
- Weekly challenge: current/progress/confirm.
- AI Daily Planner: generate plan → choose options → complete for coins + streak.
- 30-day Eco Journey with quiz grading, coins, insight chain.
- Carbon Passport impact aggregation.
- Friends, notifications, direct + squad chat (polling, reactions, replies, delete).
- Auth: signup/login/session/forgot/reset (mock email).
- Product search (DB + AI), redemption donation, coach recommendations.

**Planned / NOT implemented** (do not invent)
- "EcoScan Pro": ML forecasting, supplier/retailer portal, agentic procurement, dashboards, infra — **no `ml/`, `agents/`, `dashboard/`, `infra/` directories exist**.
- Daily advice + quiz endpoints, streak tiers, subscriptions, email verification.
- Real payments, voucher partners, push notifications, real-time chat, offline sync, admin tooling.

---

## 9. Coding rules & constraints for AI agents

1. **Describe and modify the implemented system only.** Treat `README.md` as vision; treat `db.js` + routes as truth.
2. **Never touch `backend/src/database.js`** (dead code, wrong schema).
3. **Never commit or echo credentials.** Read secrets from `backend/.env` (`JWT_SECRET`, `GEMINI_API_KEY`, `AWS_*`, Groq keys). If a key is required, add an env placeholder — never a real value.
4. **Preserve conventions:** snake_case JSON, `{ error: 'snake_case' }`, `run/get/all` helpers, defensive `ALTER TABLE` migrations, dark-forest + Playfair UI, Ionicons, `onCoinsChanged` refresh, deterministic AI fallbacks.
5. **Server is the source of truth for money/coins.** When fixing economy code, compute prices/coins server-side; never trust `cost`/`amount`/`userId` from the client.
6. **Rotate logic:** use `services/api_rotator.js` for new AI calls; always add a mock fallback.
7. **Frontend API calls** go through `src/services/api.ts`. Do not add new `BASE_URL` constants.
8. **Expo 56:** follow https://docs.expo.dev/versions/v56.0.0/ (stated in `AGENTS.md`); prefer existing SDK modules over new dependencies.
9. **No new database tables** without updating `db.js` migrations and seed scripts; keep seeds idempotent.
10. **Tests:** no runner exists — verify by running the backend and the two smoke scripts (`test_endpoints.js`, `test_social.js`) plus the Expo app.
11. **Large files require surgical edits:** `farm-screen.tsx`, `planner.tsx`, `results.tsx`, `profile/index.tsx`, `squads-screen.tsx`, `friends.tsx`, `chat/[id].tsx`.
12. **Keep scope tight:** state assumptions, avoid broad refactors, and never delete unfamiliar files without checking git history.

---

*End of context pack.*

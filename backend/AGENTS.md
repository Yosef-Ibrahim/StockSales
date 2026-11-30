# AGENTS.md — Backend (Node.js / Express / SQLite)

Read the root [`../AGENTS.md`](../AGENTS.md) first. This file only covers backend-specific rules.

---

## 1. Stack and layout

| Item | Reality |
|---|---|
| Runtime | Node.js (CommonJS) |
| Framework | Express `5.2.1` (installed) |
| Database | SQLite 3 via `sqlite3` `6.0.1`, single file at `backend/data/ecoscan.db` |
| Auth | JWT (`jsonwebtoken`) + `bcryptjs` |
| Validation | `zod` is installed but barely used |
| Rate limiting | `express-rate-limit`, auth routes only |
| AI | Groq (vision/chat) + Google Gemini, rotated from DB key pools |

```
backend/
├── src/
│   ├── index.js          ← entry point; mounts every router, calls init()
│   ├── db.js             ← THE database module: schema, init(), run/get/all
│   ├── database.js       ← legacy, unused, different schema — DO NOT IMPORT
│   ├── seed.js           ← demo users, products, keys, trees, chats
│   ├── seed-journey.js   ← 30 Eco Journey lessons
│   ├── eco5Seed.js / boshSeed.js / beshoySeed.js  ← one-off/experimental seeds
│   ├── test_endpoints.js ← HTTP smoke suite (needs a running server)
│   ├── test_social.js    ← social/chat smoke suite
│   ├── routes/*.js       ← one router per feature area
│   ├── services/
│   │   ├── ai.js         ← vision, eco advice, coach, product search, extractJson
│   │   ├── api_rotator.js← key pools, usage counting, 24h reset
│   │   └── receiptOcr.js ← AWS Textract + Gemini/Groq fallback
│   └── middleware/authMiddleware.js
└── data/ecoscan.db        ← generated, git-ignored
```

---

## 2. Run, seed, test

```powershell
cd backend
npm install
npm run seed            # creates data/ecoscan.db and demo content
npm run dev             # nodemon src/index.js → http://localhost:4000
npm run seed:journey    # optional 30-day lesson content

# in a second terminal, with the server running:
node src/test_endpoints.js
node src/test_social.js
```

- `PORT` defaults to `4000`; the server binds `0.0.0.0` so phones on the LAN can reach it.
- There is no test framework, no `npm test`, and no CI config in this repo.
- `init()` is awaited before `listen()`. If it throws, the process exits.
- `npm run seed` is idempotent for most records (`INSERT` guarded by lookups), but it is not a
  reset. Delete `data/ecoscan.db` for a clean slate, then seed again.

---

## 3. Route inventory (mounts from `src/index.js`)

| Mount | File | Key endpoints |
|---|---|---|
| `/api/auth` | `routes/auth.js` | `POST /signup`, `POST /login`, `GET /session`*, `POST /logout`, `POST /forgot-password`, `POST /reset-password` |
| `/api/scan` | `routes/scan.js` | `POST /` (barcode → name cache → AI vision) |
| `/api/scan` | `routes/ocr.js` | `POST /receipt` |
| `/api/user` | `routes/user.js` | `GET /streak`, `POST /scan-success`, `POST /eco-coins` |
| `/api/farm` | `routes/farm.js` | `GET /state`, `POST /plant`, `POST /upgrade`, `POST /upgrade-tree` |
| `/api/squads` | `routes/leaderboard.js` | `POST /create`, `POST /join`, `GET /my-squad`, `POST /leave`, `POST /add-member`, `GET /leaderboard` |
| `/api/challenge` | `routes/challenge.js` | `GET /current`, `GET /progress`, `POST /progress`, `POST /confirm-increment` |
| `/api/redemption` | `routes/redemption.js` | `POST /donate` |
| `/api/coach` | `routes/coach.js` | `GET /recommendations` |
| `/api/search` | `routes/search.js` | `GET /?q=` (SQL LIKE, then AI fallback) |
| `/api/planner` | `routes/planner.js` | `POST /generate`, `POST /complete`, `POST /generate-dynamic-question` |
| `/api/passport` | `routes/passport.js` | `GET /impact` |
| `/api/social` | `routes/social.js` | `GET /search`, `GET /friends`, `POST /friend-request`, `POST /friend-respond`, `GET /notifications`, `POST /mark-read`, `POST /squad-invite`, `POST /squad-respond` |
| `/api/chat` | `routes/chat.js` | `GET /conversations`, `POST /conversations/direct`, `GET|POST /conversations/:id/messages`, `DELETE /messages/:id`, `POST /messages/:id/reaction`, `POST /conversations/squad/:squadId` |
| `/api/journey` | `routes/advice.js` | `GET /progress`, `GET /lesson/:day`, `POST /submit` |

\* `GET /api/auth/session` is the **only** route using `authMiddleware` today.
`POST /api/user/scan-success` is under `/api/user`, not `/api/scan/user/...` (the LLM doc is wrong).

When adding a mount, place it before `app.listen` in `src/index.js` and keep alphabetical-ish
grouping.

---

## 4. Request / response conventions

- JSON only. Body limit is `10mb` (base64 images).
- `userId` is usually `parseInt(req.query.userId || req.body.userId || '1')`. Keep this
  fallback behavior unless the task explicitly asks for real auth.
- Success: return the data object directly (no envelope), e.g. `{ user: {...} }`,
  `{ leaderboard: [...] }`, `{ success: true, ... }`.
- Errors: `res.status(4xx|5xx).json({ error: 'snake_case_code' })`.
  Frontend does `if (!res.ok) throw new Error(data.error || fallback)`.
- Every route body is wrapped in `try/catch` and logs `console.error('[Area] ...', err.message)`.
- Never leak stack traces or API keys in responses.
- Use `201` for signup. Everything else defaults to `200`.

### Route template

```js
const express = require('express');
const router = express.Router();
const { run, get, all } = require('../db');

// GET /api/example?userId=1
router.get('/', async (req, res) => {
  try {
    const userId = parseInt(req.query.userId, 10) || 1;
    const rows = await all('SELECT * FROM example WHERE user_id = ?', [userId]);
    res.json({ items: rows });
  } catch (err) {
    console.error('[Example] Error:', err.message);
    res.status(500).json({ error: 'example_failed' });
  }
});

module.exports = router;
```

---

## 5. Database rules

- Use the promise helpers from `db.js` (`run`, `get`, `all`). Never touch the raw `sqlite3`
  handle in a route.
- `run()` resolves with `this` (`lastID`, `changes`) — use `result.lastID` after inserts.
- Schema lives in `init()` in `db.js`, executed on every startup. Add tables with
  `CREATE TABLE IF NOT EXISTS` and columns with the `PRAGMA table_info(...)` + `ALTER TABLE`
  guard pattern already used for `users` / `products`.
  - Note: the `squad_members.points` guard runs *before* that table's `CREATE TABLE`; the
    ALTER fails harmlessly on a fresh DB. Keep new guards next to their table creation.
- Enable/keep `PRAGMA foreign_keys = ON` (already done at the top of `init()`).
- Use `UNIQUE(...)` constraints for membership/join tables (`squad_members`,
  `challenge_progress`, `conversation_participants`, `friendships`).
- JSON is stored as TEXT (`alternatives`, `reactions`, `options`, `questions`); parse/stringify
  at the boundary.
- Dates: `TEXT` with `datetime('now')` (UTC). Day strings are `YYYY-MM-DD`.
- On a schema change, update `db.js`, the seed if needed, and `ARCHITECTURE_GUIDE.md` /
  `ECOSCAN-LLM-SYSTEM.md` table lists. Old DBs are not migrated automatically for removed
  columns.

### Tables currently created by `db.js`

`products`, `users`, `scans`, `challenges`, `challenge_progress`, `vision_apis`,
`reasoning_apis`, `squads`, `squad_members`, `planted_trees`, `user_upgrades`, `planner_logs`,
`user_streaks`, `user_challenges`, `user_subscriptions`, `friendships`, `notifications`,
`conversations`, `conversation_participants`, `messages`, `advice_apis`, `daily_advice`,
`daily_advice_streaks`, `quiz_sessions`, `eco_journey_lessons`, `eco_journey_progress`,
`eco_journey_stats`.

---

## 6. AI integration rules

There are two API "personalities":

- **Vision** (`vision_apis`): product identification, receipt images.
- **Reasoning** (`reasoning_apis`): eco advice, coach, planner, quiz, product search.
- **Advice** (`advice_apis`) exists as a table and is supported by `api_rotator`, but current
  code mostly uses `reasoning`.

Pattern to follow:

```js
const { getApiKey, incrementUsage, markLimitReached } = require('../services/api_rotator');

const activeKey = await getApiKey('reasoning');
if (!activeKey) return fallback;
try {
  // call Groq (fetch) or Gemini (@google/generative-ai) based on activeKey.provider
  const parsed = extractJson(textResult);
  await incrementUsage('reasoning', activeKey.api_key);
  return parsed;
} catch (err) {
  if (isQuotaOrKeyError(err)) {
    await markLimitReached('reasoning', activeKey.api_key);
    return retryWithNextKey(...); // existing recursive retry pattern
  }
  return fallback;
}
```

Hard rules:

- Always parse with `extractJson()` from `services/ai.js`; models sometimes wrap JSON in
  fences or add prose.
- Always provide a deterministic fallback (`getFallbackProduct`, mock advice, default coach
  text). The app must work offline/no-quota.
- Enforce the JSON schema in the prompt and validate the shape before returning.
- Keep prompts localized to Egypt/Arab brands (Domty, Juhayna, Lamar, Sekem, Abu Auf, Siwa
  dates, ful, lentils) and same-category swaps. Do not weaken the category-matching rules.
- Exactly one suggested alternative may be `sponsored: true` with an `https://ecoscan.eg/partner/...`
  stub link.
- Never log full keys; the existing 10-character prefix convention is acceptable.
- `routes/planner.js` is an existing exception that talks to providers directly; prefer
  putting new provider logic in `services/ai.js` instead of copying that pattern.
- `receiptOcr.js` uses AWS Textract first (needs AWS credentials), then falls back to
  Gemini/Groq vision, then to normalized mock items.

---

## 7. Auth & security

- `authMiddleware` verifies `Authorization: Bearer <jwt>` using
  `process.env.JWT_SECRET || 'ecoscan_default_secret_key_123'`, loads the user, sets
  `req.user`.
- JWT payload is `{ userId }` and expires in `7d`.
- Passwords are bcrypt-hashed (10 rounds, min length 6).
- Rate limits: signup/login 10 requests / 15 min per IP; forgot-password 5 / 15 min.
- Email verification tokens are generated but no email is actually sent; `email_verified` is
  not enforced.
- `POST /api/auth/forgot-password` returns a reset token directly (demo behavior). Do not
  present this as production-ready.
- **Known debt:** `src/seed.js` hardcodes Groq API keys. Do not extend or copy this; move to
  env-based seeding if you touch it, and never echo the keys.
- Password reset tokens are stored in `users.verification_token`; treat them as secrets.
- CORS is open by design for LAN demos. Do not tighten it without checking Expo web/device
  flows.

---

## 8. Domain logic that must stay consistent

- **Carbon tier:** `<= 1` → A, `<= 4` → B, else C. Used in `scan.js`, `ai.js`,
  `receiptOcr.js` and prompts.
- **Coins per successful scan:** `1 + Math.floor(Math.min(5, carbon_kg))` (see
  `routes/user.js`).
- **Streak:** compare `last_scan_date` day difference; 1 day → increment, same day → keep,
  otherwise reset. Keep `user_streaks` and `users.streak` in sync where the existing code does.
- **Challenge progress:** both `challenge_progress` and `user_challenges` tables exist; check
  which one the route reads before changing award logic.
- **Squads:** creating a squad creates its group conversation and adds members; joining adds
  the user to that conversation. Keep this when editing `leaderboard.js`.
- **Chat:** `conversation_participants.joined_at` doubles as the last-read marker. Don't
  repurpose it.
- **Farm:** tree stages are `sapling` → `young` → `mature`; planting costs coins and creates a
  certificate ID + Cairo Green Belt coordinates. Keep certificate generation deterministic-ish.
- **Eco ID:** `ECO-${userId}` (formatting exists in social routes).

---

## 9. Gotchas

1. `src/database.js` is **legacy** and writes `backend/database.sqlite`. Ignore it.
2. `seed.js` and the `*Seed.js` files are not all reachable from npm scripts; only `seed` and
   `seed:journey` are. Don't run one-off seeds blindly — they may duplicate demo data.
3. `GET /api/passport/summary` does not exist; it is `/api/passport/impact`.
4. `ECOSCAN-LLM-SYSTEM.md` says `/api/scan/user/scan-success`; the real path is
   `/api/user/scan-success`.
5. Some code uses `req.query.userId` without validation; `parseInt` is the norm.
6. SQL identifiers cannot be parameterized — the key-rotation code interpolates a table name
   derived from a fixed whitelist. Preserve that whitelist pattern.
7. `routes/scan.js` and `routes/auth.js` contain Arabic comments. Match the local language in
   those blocks; avoid drive-by translation.
8. `morgan('dev')` logging is intentional; no structured logging exists yet.

---

## 10. Backend checklist

- [ ] Router is mounted in `src/index.js`.
- [ ] New tables/columns added idempotently in `db.js`.
- [ ] Inputs validated; `userId` fallback preserved.
- [ ] Errors return `{ error: 'snake_case' }` and are logged.
- [ ] AI paths use key rotation + `extractJson` + deterministic fallback.
- [ ] `node src/test_endpoints.js` passes (add checks for new endpoints).
- [ ] No secrets or DB files committed; docs updated if the contract changed.

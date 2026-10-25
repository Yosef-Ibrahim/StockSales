# EcoScan -- Full System Documentation for LLM

> A gamified mobile app that scans product carbon footprints, provides AI-powered eco advice, rewards users with coins for sustainable choices, lets them plant virtual trees (planted in real life), compete in squads, chat with friends, and track their environmental impact.

---

## Table of Contents

1. [Tech Stack](#1-tech-stack)
2. [Project Structure](#2-project-structure)
3. [Database Schema](#3-database-schema)
4. [Backend API](#4-backend-api)
5. [Frontend Screens](#5-frontend-screens)
6. [Features & Data Flow](#6-features--data-flow)
7. [AI Integration (Groq)](#7-ai-integration-groq)
8. [Authentication](#8-authentication)
9. [Seed Data](#9-seed-data)
10. [Key Implementation Details](#10-key-implementation-details)

---

## 1. Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React Native 0.85 + Expo SDK 56 + Expo Router (file-based routing) |
| Backend | Node.js + Express 4 |
| Database | SQLite 3 (single file: `backend/data/ecoscan.db`) |
| AI | Groq API (Llama 3.3 70B Versatile + Llama 3.2 11B Vision) |
| Auth | JWT (jsonwebtoken) + bcryptjs |
| Styling | StyleSheet (no Tailwind) |
| Language | TypeScript (frontend) / JavaScript (backend) |

---

## 2. Project Structure

```
EcoScan/
├── backend/
│   └── src/
│       ├── index.js              # Express entry point, mounts all routers
│       ├── db.js                  # SQLite init + 25 table schemas
│       ├── seed.js                # Seed script (4 users + all data)
│       ├── routes/
│       │   ├── advice.js          # Daily advice + quiz + 30-day Eco Journey
│       │   ├── auth.js            # Signup, login, JWT, password reset
│       │   ├── challenge.js       # Weekly challenges with progress
│       │   ├── chat.js            # Direct + squad messaging
│       │   ├── coach.js           # AI coach recommendations
│       │   ├── farm.js            # Virtual tree planting & upgrades
│       │   ├── leaderboard.js     # Squads CRUD + global leaderboard
│       │   ├── ocr.js             # Receipt OCR scanning
│       │   ├── passport.js        # Carbon passport summary
│       │   ├── planner.js         # AI eco daily planner
│       │   ├── redemption.js      # Donate coins → plant real trees
│       │   ├── scan.js            # Product barcode/vision scan
│       │   ├── search.js          # Product search
│       │   ├── social.js          # Friends, notifications, squad invites
│       │   └── user.js            # User profile & coin operations
│       └── services/
│           └── api_rotator.js     # API key rotation (vision/reasoning/advice)
│
├── frontend/ecoscan-frontend/
│   └── src/
│       ├── app/                   # Expo Router pages
│       │   ├── (tabs)/            # Bottom tab screens
│       │   │   ├── index.tsx      # Home (Hero + ServiceGrid + ChallengeCard)
│       │   │   ├── farm.tsx       # Virtual Farm
│       │   │   ├── squads.tsx     # Squads screen
│       │   │   ├── search.tsx     # Product search
│       │   │   ├── passport.tsx   # Carbon Passport
│       │   │   └── planner.tsx    # AI Eco Planner
│       │   ├── advice.tsx         # Daily Advice + streak tiers + collect
│       │   ├── quiz.tsx           # Quiz with per-question review
│       │   ├── chat/
│       │   │   ├── index.tsx      # Chat list/inbox
│       │   │   └── [id].tsx       # Chat room (reply, reactions, delete)
│       │   ├── friends.tsx        # Friends list + add friend
│       │   ├── scan.tsx           # Camera + scan
│       │   ├── login.tsx          # Login
│       │   ├── signup.tsx         # Signup
│       │   ├── results.tsx        # Scan results
│       │   ├── redemption.tsx     # Donate coins for trees
│       │   └── forgot-password.tsx
│       ├── components/
│       │   ├── hero.tsx           # Home hero banner
│       │   ├── service-grid.tsx   # 2x3 service card grid
│       │   └── journey/           # Eco Journey modal components
│       ├── screens/
│       │   ├── home-screen.tsx    # Home composition
│       │   └── squads-screen.tsx  # Full squad management
│       ├── services/
│       │   ├── api.ts             # All API methods + TypeScript interfaces
│       │   ├── authStorage.ts     # Token/user persistence
│       │   └── coinEvents.ts      # Coin change event emitter
│       └── theme/
│           └── colors.ts          # Color palette + fonts
```

---

## 3. Database Schema (25 tables)

### Users & Auth
- **`users`** — id, name, email (unique), password_hash, email_verified, verification_token, streak, last_scan_date, eco_coins

### Products & Scans
- **`products`** — id, barcode, name, carbon_kg, category, score_tier (A/B/C), alternatives (JSON)
- **`scans`** — id, user_id, product_id, carbon_kg, created_at

### Social
- **`friendships`** — id, user_id, friend_id, status (pending/accepted), created_at (unique pair)
- **`notifications`** — id, user_id, sender_id, type (friend_request/friend_accepted/squad_invite/squad_accepted), status (unread/read), related_id, message

### Squads & Challenges
- **`squads`** — id, name (unique), invite_code (unique)
- **`squad_members`** — id, squad_id, user_id, joined_at, points
- **`challenges`** — id, week_number, name, description, target, reward_coins, active
- **`challenge_progress`** — id, user_id, challenge_id, progress, completed (unique per user+challenge)
- **`user_challenges`** — id, user_id, challenge_id, joined_at, completed, completed_at

### Chat
- **`conversations`** — id, type (direct/squad), name, squad_id
- **`conversation_participants`** — id, conversation_id, user_id, joined_at (unique pair)
- **`messages`** — id, conversation_id, sender_id, content, reply_to (self-ref), reactions (JSON), created_at

### Farm
- **`planted_trees`** — id, user_id, tree_type, growth_coins, growth_stage (sapling/young/mature), coordinate_lat, coordinate_lng, charity_partner, certificate_id, planted_at
- **`user_upgrades`** — id, user_id, upgrade_id (unique per user)

### Planner
- **`planner_logs`** — id, user_id, task_id, task_label, carbon_saved, coins_earned, level, logged_at

### API Keys (rotating pools)
- **`vision_apis`** — id, api_key, provider (groq), model_name, daily_limit (1000), usage_count, status (ready to work/out of work), last_limit_reached
- **`reasoning_apis`** — same schema
- **`advice_apis`** — same schema

### Daily Advice & Quiz
- **`daily_advice`** — id, user_id, advice_text (JSON), date, coins_awarded, collected (unique per user+date)
- **`daily_advice_streaks`** — id, user_id (unique), current_streak, longest_streak, last_claim_date, last_weekly_bonus_week, last_monthly_bonus_month
- **`quiz_sessions`** — id, user_id, questions (JSON), score, total_questions, completed, coins_awarded

### Eco Journey (30-day lesson system)
- **`eco_journey_lessons`** — id, day_number (unique), title, content, category, coin_reward, question, options (JSON), correct_index, explanation, encouragement
- **`eco_journey_progress`** — id, user_id, day_number, completed_at, answered_correctly, coins_awarded, selected_index (unique per user+day)
- **`eco_journey_stats`** — id, user_id (unique), insight_chain, best_insight_chain, lessons_completed, last_completed_date, last_completed_day

### Streaks (legacy)
- **`user_streaks`** — id, user_id, log_date, coins_earned

### Subscriptions
- **`user_subscriptions`** — id, user_id (unique), plan (free), trial_start, trial_end, subscribed_at

---

## 4. Backend API

All routes mounted under `/api/`. Server runs on port 4000.

### Auth (`/api/auth`)
| Method | Path | Purpose |
|--------|------|---------|
| POST | `/signup` | Register (name, email, password) → JWT + user |
| POST | `/login` | Login (email, password) → JWT + user |
| GET | `/session` | Validate JWT → user profile |
| POST | `/logout` | Stateless logout |
| POST | `/forgot-password` | Generate reset token |
| POST | `/reset-password` | Reset with token + newPassword |

### Scan (`/api/scan`)
| Method | Path | Purpose |
|--------|------|---------|
| POST | `/` | Scan product (barcode → name → AI vision). Returns product, carbon_kg, tier, alternatives |
| POST | `/receipt` | Scan receipt OCR, returns per-item carbon + alternatives |
| POST | `/user/scan-success` | Log scan success (coins + streak + challenge progress) |

### User (`/api/user`)
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/streak?userId=X` | User stats |
| POST | `/eco-coins` | Award/deduct coins |

### Farm (`/api/farm`)
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/state?userId=X` | Farm state + planted trees |
| POST | `/plant` | Plant tree (costs coins, generates certificate) |
| POST | `/upgrade` | Buy farm upgrade |
| POST | `/upgrade-tree` | Advance tree growth stage |

### Social (`/api/social`)
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/search` | Search users by name or Eco ID |
| GET | `/friends` | List accepted friends |
| POST | `/friend-request` | Send request by Eco ID |
| POST | `/friend-respond` | Accept/reject friend request |
| GET | `/notifications` | All notifications + unread count |
| POST | `/mark-read` | Mark single notification read |
| POST | `/squad-invite` | Invite friend to squad |
| POST | `/squad-respond` | Accept/reject squad invite |

### Chat (`/api/chat`)
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/conversations` | List user's conversations (with last message, unread count) |
| POST | `/conversations/direct` | Get or create 1-on-1 chat |
| GET | `/conversations/:id/messages` | Paginated messages (`?before=`, `?limit=`) |
| POST | `/conversations/:id/messages` | Send message (optional `replyTo` for thread replies) |
| DELETE | `/messages/:id` | Soft-delete own message |
| POST | `/messages/:id/reaction` | Toggle emoji reaction (heart, thumbs-up, etc.) |
| POST | `/conversations/squad/:squadId` | Get or create squad group chat |

### Journey / Daily Advice (`/api/journey`)
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/today?userId=X` | Get today's advice (generates via AI if not exists) |
| POST | `/collect` | Collect daily coin + update streak + weekly/monthly bonuses |
| GET | `/streak?userId=X` | Streak stats |
| POST | `/quiz/start` | Start quiz session (5 questions, hides answers) |
| POST | `/quiz/submit` | Submit answers → score + coins + per-question review |
| GET | `/progress?userId=X` | 30-day Eco Journey progress |
| GET | `/lesson/:day` | Single Eco Journey lesson |
| POST | `/submit` | Submit Eco Journey answer |

### Squads / Leaderboard (`/api/squads`)
| Method | Path | Purpose |
|--------|------|---------|
| POST | `/create` | Create squad with invite code |
| POST | `/join` | Join via code |
| GET | `/my-squad?userId=X` | List user's squads with members |
| POST | `/leave` | Leave squad |
| POST | `/add-member` | Add by exact username |
| GET | `/leaderboard` | Global top 20 by eco_coins |

### Challenge (`/api/challenge`)
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/current` | Current active challenge |
| GET | `/progress?userId=X` | User's challenge progress |
| POST | `/progress` | Set progress + award coins |
| POST | `/confirm-increment` | Increment progress (guarded by action type) |

### Other Routes
| Mount | Routes |
|-------|--------|
| `/api/coach` | AI coach recommendations |
| `/api/search` | Product search by name |
| `/api/planner` | AI daily planner actions |
| `/api/passport` | Carbon passport summary |
| `/api/redemption` | Donate coins → real trees |

---

## 5. Frontend Screens

### Tab Screens (bottom navigation)
| Screen | File | Description |
|--------|------|-------------|
| **Home** | `(tabs)/index.tsx` | Hero banner (Scan + Learn & Earn) + service grid (6 cards) + challenge card |
| **Farm** | `(tabs)/farm.tsx` | Virtual farm: grid of planted trees with growth stages, certificates, map links |
| **Squads** | `(tabs)/squads.tsx` | 3 tabs: Squad (members + chat), Leaderboard (ranked), Join/Create squad |
| **Search** | `(tabs)/search.tsx` | Search products by name → carbon data + tier badges |
| **Passport** | `(tabs)/passport.tsx` | Total CO2 saved, coins, streak, breakdown by category (scanner/planner/challenges) |
| **Planner** | `(tabs)/planner.tsx` | AI wizard: category selection → preferences → generated checklist → log completions |

### Stack Screens
| Screen | File | Description |
|--------|------|-------------|
| **Advice** | `advice.tsx` | Streak card (Newcomer→Legend tiers), today's eco tip, fun fact, collect coin button, quiz card |
| **Quiz** | `quiz.tsx` | 5 MCQ questions with progress bar → result card (score, coins) → per-question review (user answer, correct answer, explanation) |
| **Chat List** | `chat/index.tsx` | All conversations grouped by squad/direct with last message preview + unread badge |
| **Chat Room** | `chat/[id].tsx` | Messages with sender names, long-press for emoji picker (reaction + reply), delete own message, auto-poll every 10s |
| **Friends** | `friends.tsx` | Eco ID card, Friends tab (stats + chat + squad invite), Add Friend search |
| **Scan** | `scan.tsx` | Camera/gallery picker → single product scan or receipt OCR scan |
| **Results** | `results.tsx` | Scan result: product info, tier badge, carbon kg, alternatives list |
| **Redemption** | `redemption.tsx` | Donate 25/75 coins → real tree, certificate modal with map link |
| **Login/Signup** | `login.tsx`, `signup.tsx` | Auth forms with password strength, JWT persistence |

### Components
| Component | File | Description |
|-----------|------|-------------|
| Hero | `components/hero.tsx` | Background image, "Scan now" button, "Learn & Earn" → `/advice` |
| Service Grid | `components/service-grid.tsx` | 2-column grid of 6 service cards linking to each screen |
| Journey Modals | `components/journey/` | DayPicker, LessonInfo, Question, CorrectResult, WrongResult modals for 30-day Eco Journey |
| Squads Screen | `screens/squads-screen.tsx` | Full squad management with tabs |

### Theme
| Token | Value | Usage |
|-------|-------|-------|
| `bgPrimary` | `#0F1A12` | Main background (dark green) |
| `bgCard` | `#15211A` | Card background |
| `gold` | `#E8C46A` | Accent color |
| `sage` / `sageLight` | `#8FA888` / `#A8C2A0` | Eco/positive colors |
| `tierA` | `#7FB069` | Green tier (best) |
| `tierB` | `#D4A35D` | Yellow tier |
| `tierC` | `#C97B5A` | Orange tier (worst) |

---

## 6. Features & Data Flow

### 6.1 Product Scanning
1. User captures photo (camera or gallery) on `scan.tsx`
2. `POST /api/scan` receives base64 image
3. Backend checks barcode cache → product name cache → AI vision (Groq Llama Vision)
4. AI identifies product name, category, estimates carbon_kg
5. Returns: product data, carbon tier (A/B/C), alternatives list + impact equivalents
6. Frontend `results.tsx` displays the result + alternatives
7. Coins awarded + streak updated + challenge progress incremented via `/api/user/scan-success`

### 6.2 AI Eco Planner
1. User opens `planner.tsx` → selects category (diet, transport, shopping, energy, waste, water)
2. Answers preference questions (multi-select: local food, bulk buying, etc.)
3. `POST /api/planner/generate` → Groq LLama generates personalized checklist
4. User logs each task completion → `POST /api/planner/log` → earns coins + carbon_saved tracked
5. Passport screen aggregates total savings from planner logs

### 6.3 Daily Advice & Quiz
1. User opens `advice.tsx` → `GET /api/journey/today?userId=X`
2. If no advice yet for today → Groq generates personalized tip with Egyptian context
3. Streak card shows tier (Newcomer/Dedicated/Champion/Legend) with icons + colors
4. User presses "Collect +1 Coin" → `POST /api/journey/collect`
5. Streak logic: consecutive days = streak++; weekly (7-day) = +5 bonus; monthly (30-day) = +20 bonus
6. First-time user sees celebration overlay animation
7. "Eco Quiz" button → `quiz.tsx` → `POST /api/quiz/start` → 5 MCQ questions
8. Submit → `POST /api/quiz/submit` → score, coins, per-question review with explanations

### 6.4 Chat System
1. Conversation list at `/chat` → `GET /api/chat/conversations?userId=X`
2. Shows squads and direct chats with last message + unread count
3. Chat room at `/chat/[id]` → `GET /api/chat/conversations/:id/messages`
4. Sends via `POST /api/chat/conversations/:id/messages` (optional `replyTo` for threads)
5. Long-press message → emoji picker → `POST /api/chat/messages/:id/reaction`
6. Delete own message → `DELETE /api/chat/messages/:id`
7. Auto-polling every 10 seconds for new messages
8. Squad chat auto-created when squad is created (all members auto-joined)

### 6.5 Virtual Farm
1. `farm.tsx` → `GET /api/farm/state?userId=X`
2. Shows all planted trees with growth stages (sapling → young → mature)
3. Growth coin costs: sapling to young = +40, young to mature = +80
4. Each tree has: type (Neem, Olive, Acacia, etc.), GPS coordinates in Egypt, charity partner, certificate ID
5. Plant new tree via `POST /api/farm/plant` (costs 30 coins for sapling)
6. Donate via `redemption.tsx` → `POST /api/redemption/donate` → plants real tree + certificate

### 6.6 Squads & Challenges
1. Weekly challenges (e.g., "Local Hero" = scan 7 Egyptian products)
2. Progress tracked per user, completion awards coins + squad points
3. Squad leaderboard ranked by points
4. Friend → invite to squad → notification → accept → added as member

### 6.7 Social Features
1. Eco ID system (format: ECO-userId)
2. Search users by name or Eco ID
3. Send friend request → notification to target → accept/reject
4. Squad invite → notification → accept → auto-add to squad + squad chat
5. Notification polling every 30 seconds

### 6.8 Carbon Passport
1. `passport.tsx` → `GET /api/passport/summary?userId=X`
2. Aggregates: total CO2 scanned, CO2 saved (planner), coins earned, streak
3. Breakdown by source: scanner entries, planner tasks, challenge completions

---

## 7. AI Integration (Groq)

### API Key Rotation (`services/api_rotator.js`)
- Three separate pools: `vision_apis`, `reasoning_apis`, `advice_apis`
- Each key has daily_limit=1000, usage_count, status, last_limit_reached
- `getApiKey(type)`: resets expired keys (24h cooldown), returns first ready key
- `incrementUsage()`: counts toward daily limit
- `markLimitReached()`: on 429/quota error, marks key exhausted
- Fallback to `process.env.GROQ_API_KEY` or `GEMINI_API_KEY` if no DB keys ready

### AI Usage Points
| Feature | Model | Prompt Style |
|---------|-------|-------------|
| Product scan | Llama 3.2 11B Vision | Analyzes product image → JSON output with name, category, carbon_kg, tier, alternatives |
| Daily Eco Advice | Llama 3.3 70B | Personalized with user context (streak, coins), Egyptian/local context |
| Eco Quiz | Llama 3.3 70B | Generates 5 MCQ questions about Egypt/Arab world environmental topics |
| Eco Planner | Llama 3.3 70B | Generates personalized daily checklist based on user preferences |
| Coach | Llama 3.3 70B | Aggregate weekly/monthly recommendations |

### Advice Generation Flow
```
GET /api/journey/today
  → Check daily_advice table (cached for today)
  → If missing → callGroqChat() with user context (name, streak, coins)
  → Parse JSON response { advice: string, tip: string }
  → Store in daily_advice table
  → Return to user
```

### Quiz Generation Flow
```
POST /api/quiz/start
  → Check for active incomplete session
  → If none → generateQuizQuestions() → callGroqChat()
  → Parse JSON array of { question, options, correctIndex, explanation }
  → Strip correctIndex + explanation from response (sent only on submit)
  → Store full data in quiz_sessions
```

---

## 8. Authentication

### Flow
1. POST `/api/auth/signup` → bcrypt hash → INSERT → JWT (`{ id, email }`) → return token + user
2. POST `/api/auth/login` → find by email → compare bcrypt → JWT → return
3. Frontend stores token in AsyncStorage (native) / localStorage (web) via `authStorage.ts`
4. All protected routes use `authMiddleware` that decodes and verifies JWT
5. Token expiry handled on session validation (`GET /api/auth/session`)

### Rate Limiting
- Signup: 10 requests / 15 minutes
- Login: 10 requests / 15 minutes
- Forgot password: 5 requests / 15 minutes

---

## 9. Seed Data (4 Users)

Run `npm run seed` from `backend/` to populate the database.

| Name | Email | Password | Eco Coins | Streak | Trees |
|------|-------|----------|-----------|--------|-------|
| Samah Ali | samah@example.com | password123 | 520 | 12 days | 8 |
| Mariam Hassan | mariam@example.com | password123 | 312 | 21 days | 6 |
| Ahmed Khaled | ahmed@example.com | password123 | 189 | 7 days | 4 |
| Nour Youssef | nour@example.com | password123 | 156 | 5 days | 3 |

**Pre-loaded content:**
- All 4 users are friends with each other (complete graph)
- Squad "Nile Eco-Warriors" (invite code: NILE-ECOWAR24)
- Squad chat with 6 messages
- Direct chat Samah ↔ Mariam with 3 messages (includes reply + reaction)
- 200 mock products + 14-day scan history for all users
- Samah has 5 specific branded products scanned (Domty, Egyptian Strawberries, Abu Auf, Juhayna, Imported Chocolate)
- 8 trees for Samah (Neem, Ficus, Acacia, Moringa, Olive, Jacaranda, Bougainvillea, Cassia)
- Daily advice for today + streak (1 current, 21 longest)
- Quiz session (4/5 correct, 10 coins awarded)
- 2 unread notifications for Samah
- "Local Hero" challenge (scan 7 Egyptian products) active with progress
- 5 vision + 4 reasoning + 7 advice Groq API keys

---

## 10. Key Implementation Details

### Streak Tier System
| Streak | Tier | Icon | Color | Bonus |
|--------|------|------|-------|-------|
| 1-2 | Newcomer | leaf-outline | muted | - |
| 3-6 | Getting Started | flame | gold | - |
| 7-13 | Dedicated | medal | sageLight | +5 coins weekly |
| 14-29 | Champion | shield-checkmark | #C0A050 | - |
| 30+ | Legend | trophy | #FF6B35 | +20 coins monthly |

### Streak Calculation Logic
- Consecutive daily claims = streak increases
- Miss a day = streak resets to 1
- Weekly bonus: if streak ≥ 7 and week number hasn't been claimed
- Monthly bonus: if streak ≥ 30 and month number hasn't been claimed
- Bonuses are one-time per period

### Chat Polling
- Chat room polls every 10 seconds for new messages (`setInterval`)
- Uses `?before=` cursor for pagination (load older messages)
- `joined_at` column re-used as last-read marker (no separate read tracking)

### Notification Polling
- `top-nav.tsx` polls `GET /api/social/notifications` every 30 seconds
- Shows unread count badge
- Friend request/squad invite notifications include Accept/Reject buttons (shown only when `isUnread`)

### File-Based Routing (Expo Router)
- Files in `src/app/` auto-register as routes
- `(tabs)/` directory = bottom tab navigator
- `[id].tsx` = dynamic route parameter
- No manual route configuration needed

### Base URL Resolution
- Web: `window.location.hostname:4000/api`
- Android emulator: `10.0.2.2:4000/api`
- iOS/physical device: `hostIp:4000/api` (from Expo hostUri)

### Coin Events
- Custom event emitter (`coinEvents.ts`) dispatches global "coins_changed" events
- Screens subscribe to update coin balance in real-time (e.g., after collect, quiz submit, scan, donation)

### Error Handling Pattern
- All backend routes wrapped in try/catch → return `{ error: 'error_code' }` with 500 status
- Frontend checks `if (!res.ok)` → throws with `data.error || 'Fallback message'`
- Alert.alert displays user-facing error messages

---

*Generated for LLM comprehension of the EcoScan project. All code, schema, and flows reflect the actual running system.*

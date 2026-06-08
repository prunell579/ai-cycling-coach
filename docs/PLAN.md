# AI Coach App — Build Plan

Initial session: https://opncd.ai/share/ADUIOMHi


A web app that hosts a personal AI coach for amateur cyclists. Ingests training data from Intervals.ICU, analyzes it, and generates structured weekly training plans using Joe Friel's periodization methods.

---

## Architecture

```
┌─────────────┐     HTTP/JSON      ┌──────────────┐     ┌──────────────┐
│  Next.js     │ ◄──────────────► │  FastAPI       │ ──► │  PostgreSQL   │
│  (frontend)  │                   │  (backend)     │     │              │
│              │                   │                │     │  users       │
│  - Landing   │                   │  - /api/chat   │     │  profile     │
│  - Login     │                   │  - /api/plan   │     │  training    │
│  - Chat UI   │                   │  - /api/sync   │     │  plans       │
│  - Season    │                   │  - /api/goals  │     │  messages    │
│  config      │                   │                │     │              │
└─────────────┘                   └───────┬────────┘     └──────────────┘
                                          │
                                          ├──► OpenAI API (GPT-4o)
                                          │
                                          └──► Intervals.ICU API
```

- **Frontend**: Next.js (TypeScript), deployed on Vercel
- **Backend**: Python FastAPI, deployed on Railway/Fly.io
- **Database**: PostgreSQL (local Docker for dev, managed service for prod)
- **AI**: Direct OpenAI API calls (no framework). Start with GPT-4o, iterate.
- **Auth**: Google OAuth via NextAuth.js on frontend; JWT passed to FastAPI.

---

## Project Structure

```
ai-coach-app/
├── frontend/                  # Next.js (TypeScript)
│   ├── pages/
│   │   ├── index.tsx          # Landing page
│   │   ├── dashboard.tsx      # Main app (protected)
│   │   ├── season.tsx         # Season setup wizard
│   │   └── api/auth/          # NextAuth Google OAuth
│   ├── components/
│   │   ├── ChatWindow.tsx     # Chat with coach
│   │   ├── WeekPlan.tsx       # Planned week display
│   │   ├── WeekSummary.tsx    # Past week analysis
│   │   └── SeasonConfig.tsx   # Goals + availability form
│   └── styles/
│       └── globals.css
│
├── backend/                   # Python FastAPI
│   ├── app/
│   │   ├── main.py            # App entry, CORS, routers
│   │   ├── config.py          # Settings (env vars)
│   │   ├── database/
│   │   │   ├── connection.py  # SQLAlchemy engine + session
│   │   │   ├── models.py      # ORM models
│   │   │   └── migrations/    # Alembic
│   │   ├── routers/
│   │   │   ├── auth.py        # JWT validation
│   │   │   ├── chat.py        # Chat endpoint
│   │   │   ├── training.py    # Sync + summary endpoints
│   │   │   ├── planning.py    # Plan generation + retrieval
│   │   │   └── goals.py       # Season goals CRUD
│   │   ├── services/
│   │   │   ├── intervals_client.py  # Intervals.ICU API wrapper
│   │   │   ├── coach_agent.py       # GPT-4o orchestration
│   │   │   └── training_analyzer.py # CTL/ATL/TSB, zones, load
│   │   ├── prompts/
│   │   │   ├── system.txt     # Joe Friel coaching persona
│   │   │   └── week_analysis.txt
│   │   └── schemas/
│   │       └── models.py      # Pydantic schemas
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml         # Postgres + FastAPI for local dev
├── PLAN.md
└── notes.txt
```

---

## Database Schema (MVP)

### `users`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK |
| google_id | str | From Google OAuth |
| email | str | |
| created_at | timestamptz | |

### `athlete_profiles`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK, FK → users |
| ftp | int | watts |
| weight_kg | float | |
| max_hr | int | |
| resting_hr | int | |
| weekly_availability_hours | float | Set once, override via chat |
| intervals_api_key | str | Encrypted. Hardcoded for MVP. |

### `season_goals`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK, FK → users |
| a_event | str | e.g. "Marathon des Alpes, July 2027" |
| a_event_date | date | |
| b_events | jsonb | List of {name, date} |
| season_phase | str | base / build / peak / race / transition |
| notes | text | Free text |

### `training_weeks`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK, FK → users |
| week_start | date | Monday |
| raw_data | jsonb | Full Intervals.ICU response |
| total_tss | float | |
| total_hours | float | |
| ctl | float | Chronic training load |
| atl | float | Acute training load |
| tsb | float | Training stress balance |
| time_in_zones | jsonb | {z1: mins, z2: mins, ...} |
| rpe_avg | float | |
| created_at | timestamptz | |

### `planned_weeks`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK, FK → users |
| week_start | date | Monday |
| plan | jsonb | `[{day, type, duration, zone, notes}]` |
| generated_by | str | "gpt-4o" |
| user_feedback | text | After completion |
| created_at | timestamptz | |

### `chat_messages`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK, FK → users |
| role | str | "user" | "assistant" |
| content | text | |
| context | jsonb | What was sent to the model (goals, past weeks) |
| created_at | timestamptz | |

---

## Build Phases

### Phase 1 — Scaffold & Auth

1. **Initialize projects**
   - `npx create-next-app@latest frontend` with TypeScript + Tailwind
   - FastAPI skeleton in `backend/` with health endpoint
   - `docker-compose.yml` with Postgres

2. **Database setup**
   - SQLAlchemy models for all tables above
   - Alembic init + first migration
   - Connection session middleware

3. **Auth flow**
   - NextAuth.js with Google provider on frontend
   - Protected `/dashboard` route
   - On login: POST user data to FastAPI `/api/auth/login`
   - FastAPI validates JWT from NextAuth (verify with Google)

4. **Verify**: Login → redirect to dashboard → API health check visible

### Phase 2 — Data Ingestion from Intervals.ICU

5. **Intervals.ICU client** (`intervals_client.py`)
   - `GET /api/v1/athlete` → profile
   - `GET /api/v1/activities?start=<date>&end=<date>` → week's workouts
   - MVP: API key hardcoded in `config.py`
   - Rate limit handling, error handling, pagination

6. **Sync endpoint** (`POST /api/sync`)
   - Fetches latest complete week from Intervals.ICU
   - Stores raw data + computed metrics in `training_weeks`
   - Computes: total TSS, hours, time-in-zones, CTL/ATL/TSB

7. **Training analyzer** (`training_analyzer.py`)
   - CTL/ATL/TSB calculation (exponential weighted moving average)
   - Zone distribution (based on FTP/HR zones from Intervals.ICU)
   - Trend comparison vs previous 4 weeks
   - Weekly summary builder (structured text for the LLM)

8. **Verify**: `POST /api/sync` returns structured weekly summary

> **Known issue (2026-06-08):** TSS (training_load), CTL/ATL/TSB are returning
> zero. The `training_load` field may not be named exactly `training_load` in the
> API response, or it may live under a different key per activity type. Need to
> inspect the raw Intervals.ICU activity JSON and map the correct field(s).

### Phase 3 — AI Coaching Engine

9. **System prompt** (`prompts/system.txt`)
   - Persona: experienced cycling coach using Joe Friel's methods
   - Training zones explained (power-based, HR-based)
   - Periodization: base → build → peak → race → transition
   - Progressive overload rules (max 10% TSS/week increase)
   - Recovery week every 3-4 weeks
   - Output format: structured JSON for planned week

10. **Coach agent** (`coach_agent.py`)
    - `analyze_week(user_id, week_start)` → GPT-4o call with: athlete profile, season goals, past 4 weeks summary, current CTL/ATL/TSB → returns text analysis + suggestions
    - `generate_plan(user_id, week_start, availability_override=None)` → GPT-4o call with same context + optional availability change → returns structured weekly plan JSON
    - `chat(user_id, message)` → full conversation with context injected (latest week summary, goals, recent messages)

11. **Plan validation**
    - Safety checks after GPT response: max hours, max TSS increase, recovery day spacing
    - Fallback: if validation fails, re-prompt with constraint or reject

12. **Verify**: Chat returns coaching response, plan generation produces valid JSON

### Phase 4 — Frontend UI

13. **Landing page** (`/`)
    - Hero section: "Your AI cycling coach"
    - Feature highlights: sync with Intervals.ICU, periodized plans, chat
    - "Get Started" → Google login

14. **Season setup** (`/season`)
    - Form: A-event name + date, B-events, season phase
    - Availability: default weekly hours
    - Save to `season_goals` table

15. **Dashboard layout** (`/dashboard`)
    - Sidebar: Chat | This Week | Past Weeks | Season
    - Main area changes based on selection

16. **Chat component** (`ChatWindow.tsx`)
    - Message list (user + coach bubbles)
    - Text input + send
    - Auto-scroll to bottom
    - Loading state while waiting for API

17. **Week plan display** (`WeekPlan.tsx`)
    - Structured text table: day | workout type | duration | zone | notes
    - Expandable sections
    - "Export as text" button (plain text copy)

18. **Past week summary** (`WeekSummary.tsx`)
    - Key metrics: TSS, hours, CTL/ATL/TSB trend
    - Coach's post-week analysis

19. **Verify**: Full flow works — login → sync → chat → generate plan → export

### Phase 5 — Deploy

20. **Dockerize backend** — `Dockerfile` with Python image
21. **Deploy FastAPI** on Railway (or Fly.io)
    - Environment variables: `DATABASE_URL`, `OPENAI_API_KEY`, `INTERVALS_API_KEY`, `GOOGLE_CLIENT_ID`
22. **Deploy Next.js** on Vercel
    - Connect GitHub repo
    - Frontend env vars: `NEXT_PUBLIC_API_URL=<railway-url>`
23. **Set up managed PostgreSQL** (Railway or Neon)
24. **Custom domain** (optional)

---

## Key Decisions

| Topic | Choice | Rationale |
|---|---|---|
| AI framework | Direct OpenAI calls (no LangChain) | Simple, fast, easy to debug. Add framework if/when complexity demands it. |
| Availability | Profile-level default + chat overrides | UI stays simple, flexibility via natural language. |
| Export format | Structured text first, then Intervals.ICU push | Text is trivially implementable. Push requires write API access. |
| Multi-user | No (MVP is single-user) | Hardcoded API key, single profile. Add multi-user when launching. |
| Training zones | FTP-based (power) + HR fallback | Power is more accurate for planning. HR for riders without PM. |
| Coaching method | Joe Friel periodization (hardcoded in prompt) | Start with one well-defined method. Make swappable later. |

---

## Risks & Mitigations

| Risk | Mitigation |
|---|---|
| LLM generates harmful training loads | Validation layer caps TSS increase, max hours, recovery spacing |
| Intervals.ICU API changes | Wrap in adapter service; one place to update |
| Coaching advice is wrong/unhelpful | User feedback loop: rate each plan + weekly analysis |
| Cost of GPT-4o calls | Cache training summaries, limit context to 4 weeks, consider GPT-4o-mini for chat |
| User churn from bad initial experience | Let user edit generated plans before accepting |

---

## Future Ideas (Post-MVP)

- Push planned workouts to Intervals.ICU calendar
- Rider profile import from Intervals.ICU (FTP, weight, HR zones)
- Multiple coaching methodologies (polarized, pyramidal, custom)
- Mobile notifications
- Public signup (multi-user)
- Plan version history & A/B comparison
- Weather-aware planning (tailwind/headwind days via forecast API)
- Weekly email summary

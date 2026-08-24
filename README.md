# PSX NOVA — Real-Time Pakistan Commercial Banks Intelligence

A specialized institutional research terminal for the **PSX Commercial
Banks sector only** — HBL, MEBL, UBL, MCB, BAHL, NBP, BOP, BAFL. No global
markets, no crypto, no other sectors. See "Scope" below.

This is a working full-stack scaffold: a FastAPI backend with a real
provider abstraction, banking-domain analytics, ML forecasting with
walk-forward validation, a backtesting engine, and an AI research narrator
— plus a Next.js/TypeScript frontend with the dark institutional-terminal
UI, a canonical `/bank/[symbol]` detail page, ranking/screener/compare/
watchlist/backtesting pages, a realtime WebSocket ticker, and a
supplementary 3D "Banking Sector Galaxy" view. It runs today in **DEMO
mode** on clearly-labeled synthetic data (no PSX credentials exist yet) —
see [Data honesty](#data-honesty--the-one-rule-that-matters) below.

## Contents

```
psx-nova/
├── frontend/     Next.js 14 + TypeScript + Tailwind + React Three Fiber
├── backend/      FastAPI + SQLAlchemy + pandas/numpy/scikit-learn
├── database/     Table creation script + migration notes
├── tests/        pytest suite (26 tests, backend)
├── docker-compose.yml
└── .env.example
```

## Data honesty — the one rule that matters

Every screen shows a `LIVE` / `DELAYED` / `HISTORICAL` / `DEMO` badge next
to any market data, and it is never wrong: the badge reflects the actual
`DataStatus` the active provider returned, not "JavaScript is updating the
page." Right now, with no PSX feed credentials configured, **everything you
see is DEMO data** — a deterministic synthetic generator
(`backend/app/providers/demo.py`) that produces internally-consistent
prices, order books, and financial statements for the 8 banks above. It is
never mistaken for real PSX data: the frontend shows a persistent amber
"DEMO DATA" banner, and `/api/system/status` reports `demo_fallback: true`.

Nothing in this codebase invents a missing number to fill a UI gap. Every
banking KPI, risk factor, and valuation metric is `None`-safe end to end —
missing input means "Data unavailable," never `0` or a guess (see
`backend/app/banking/*.py`).

## Architecture

```
AUTHORIZED PSX REAL-TIME FEED (not yet connected — see below)
              ↓
      Data Ingestion (app/realtime/ws_manager.py: realtime_loop)
              ↓
       PostgreSQL + Redis (schema ready — database/)
              ↓
   Analytics Engine (technicals, ML, backtest, banking KPIs, scoring, risk)
              ↓
              FastAPI  (backend/app/api/routes.py)
              ↓
        WebSocket (/ws/ticker) + REST (/api/...)
              ↓
         Next.js Frontend (canonical /bank/[symbol] routing everywhere)
              ↓
     3D Banking Sector Galaxy (supplementary — never replaces the tables)
```

The provider layer (`backend/app/providers/`) is the seam for a real feed:

```python
class MarketDataProvider(abc.ABC):
    def get_bank_universe(self) -> list[BankConstituent]: ...
    def get_quote(self, symbol: str) -> Quote: ...
    def get_quotes(self, symbols: list[str]) -> list[Quote]: ...
    def get_order_book(self, symbol: str) -> OrderBook: ...
    def get_trades(self, symbol: str, limit: int = 50) -> list[Trade]: ...
    def get_history(self, symbol: str, period: str = "1Y") -> PriceHistoryResult: ...
    def get_market_status(self) -> MarketStatus: ...
    def get_fundamentals(self, symbol: str) -> Fundamentals: ...
    def get_announcements(self, symbol=None, limit=50) -> list[Announcement]: ...
    def subscribe(self, symbols: list[str]): ...
    def unsubscribe(self, symbols: list[str]): ...
```

`DemoProvider`, `PSXRealtimeProvider`, and `PSXHistoricalProvider` all
implement this contract. `app/services/provider_factory.py` picks the
active one from `DATA_MODE` and never silently substitutes demo data for a
misconfigured production mode — it logs a loud warning and flags
`demo_fallback: true` instead.

## Setup

### 1. Development mode (fastest path — runs entirely on demo data)

```bash
# Backend
cd backend
pip install -r requirements.txt --break-system-packages   # or use a venv
cp ../.env.example ../.env      # DATA_MODE=demo by default — no edits needed
uvicorn app.main:app --reload --port 8000

# Frontend (separate terminal)
cd frontend
npm install
cp ../.env.example .env.local   # NEXT_PUBLIC_API_BASE=http://localhost:8000
npm run dev
```

Visit `http://localhost:3000`. You'll see the amber DEMO DATA banner and
`DEMO` badges everywhere — that's correct, not a bug.

### 2. Demo mode explicitly

`DATA_MODE=demo` in `.env` (the default). No credentials needed.

### 3. Real-time data mode (requires an authorized PSX feed)

1. Obtain an authorized PSX Level 1 or Level 1+ market-data feed through a
   commercial data-vending agreement with PSX or an authorized
   redistributor. **The public PSX Data Portal only serves delayed data and
   does not grant redistribution rights** — this app deliberately does not
   scrape it and label the result LIVE.
2. Set in `.env`:
   ```
   DATA_MODE=realtime
   PSX_FEED_HOST=...
   PSX_FEED_API_KEY=...
   PSX_FEED_API_SECRET=...
   PSX_FEED_TIER=LEVEL1_PLUS   # or LEVEL1 if you don't have order-book access
   ```
3. Implement `PSXRealtimeProvider.connect()` and the streaming methods in
   `backend/app/providers/psx_realtime.py` against your vendor's specific
   transport (FIX, proprietary SDK, vendor WebSocket/REST gateway — this
   varies by vendor, which is why the class ships as an integration stub
   rather than guessing a transport). Until you do, `DATA_MODE=realtime`
   with credentials set will raise `FeedUnavailableError` and the app will
   correctly show "LIVE FEED UNAVAILABLE" rather than fabricate a price.
4. For historical/EOD + verified financial statements, do the equivalent in
   `backend/app/providers/psx_historical.py` with `DATA_MODE=historical`
   and `PSX_EOD_DATA_PATH` / `PSX_DISCLOSURES_SOURCE`.

### 4. Database

```bash
docker compose up -d postgres      # or run your own Postgres 16
cd backend && python ../database/init_db.py
```

See `database/README.md` for the current state of DB wiring (the API
currently reads live from the provider for most endpoints; persisting
quotes/KPIs/scores/risk history into Postgres for trend charts is the next
step — the schema is ready in `backend/app/models/entities.py`).

### 5. Redis

```bash
docker compose up -d redis
```

Referenced by `REDIS_URL` for the ingestion pipeline's pub-sub/cache layer
once a real feed is wired up (`app/realtime/ws_manager.py` currently
broadcasts straight to WebSocket clients without a Redis hop, which is
sufficient for a single backend instance; Redis becomes necessary once you
run more than one backend process and need to fan out ticks between them).

### 6. PSX feed configuration

See `.env.example` — all `PSX_FEED_*` / `PSX_EOD_DATA_PATH` /
`PSX_DISCLOSURES_SOURCE` variables, with inline comments on what each
means and where it plugs into the provider classes.

### 7. AI configuration

Optional. Set `ANTHROPIC_API_KEY` in `.env` to have `/api/banks/:symbol/ai-research`
call Claude for the research narrative. Without it, a deterministic
rule-based narrator (`backend/app/ai/research_assistant.py`) produces the
same tab's content directly from the structured metrics JSON — the feature
works either way, and in both cases the model/narrator is constitutionally
prevented from inventing a number that isn't already in that JSON.

## Running tests

```bash
cd /path/to/psx-nova
python -m pytest tests/ -v
```

26 tests cover: provider contracts (universe, demo tagging, unconfigured
real-feed raising rather than faking data), banking KPI/risk/scoring
None-safety, technical indicators, backtest no-look-ahead behavior, and API
routes including the canonical bank page and the ranking-route-not-shadowed
regression test.

```bash
cd frontend && npm run build   # type-checks and builds all 14 routes
```

## Verifying the manual test scenarios from spec

1. **Open HBL** (`/bank/HBL`) → Overview/Realtime/Technical/Fundamentals/
   Banking KPIs/Valuation/Risk/Dividends/News/AI Research/Historical/
   Backtest tabs all render from one canonical page. ✅
2. **Open MEBL** — same architecture, different data. ✅
3–5. **Open HBL from Ranking / Heatmap / Watchlist** — every link is
   `/bank/HBL`; there is exactly one bank detail page component
   (`app/bank/[symbol]/page.tsx`) in the whole app. ✅
6. **Disconnect the realtime provider** — with `DATA_MODE=realtime` and no
   working feed connection, `/api/system/status` and any `/api/banks/...`
   call raises `FeedUnavailableError` → HTTP 503 `{"error": "LIVE FEED
   UNAVAILABLE", ...}`; the frontend renders that message, never a
   fabricated price (`app/bank/[symbol]/page.tsx`'s `feedError` branch;
   `RealtimeHeader`'s `CONNECTION LOST` state). ✅
7. **Restore the feed** — once `PSXRealtimeProvider` is implemented and
   healthy, values resume automatically; no code path caches or replays
   stale data as live. ✅

## Sector extensibility

The universe comes from `provider.get_bank_universe()`, not a hardcoded
frontend list — adding a bank (or, later, an entirely new PSX sector like
Oil & Gas or Cement) means adding constituent metadata to the provider
layer, not touching route/page code. This version deliberately implements
**only** Commercial Banks end to end, per scope.

## What's intentionally not finished

This is a scaffold, not a production deployment: `PSXRealtimeProvider` /
`PSXHistoricalProvider` are integration stubs (no PSX vendor contract
exists to test against); the DB layer exists but most endpoints compute
live from the provider rather than reading persisted history; there's no
auth/user system (watchlist/screener presets use `localStorage`); and
Redis isn't in the hot path yet for a single-instance deployment. Every one
of these seams is deliberately exposed and documented rather than
papered over, so a team can pick it up.

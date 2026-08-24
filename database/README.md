# Database

PostgreSQL is the target database (see `backend/app/models/entities.py` for
the SQLAlchemy schema: Bank, BankQuote, BankOrderBook, Trade, PriceHistory,
BankFundamentals, BankKPI, BankRiskSnapshot, BankScore, Announcement,
NewsItem, Watchlist, Alert, Backtest, ModelEvaluation).

## Quick start (dev)

```bash
# start Postgres (see docker-compose.yml at repo root), then:
cd backend
python ../database/init_db.py
```

This creates all tables from the SQLAlchemy models against `DATABASE_URL`.

## Note on the demo/API layer

The current API layer (`backend/app/api/routes.py`) reads directly from the
active `MarketDataProvider` (demo or authorized PSX feed) rather than the
database for most endpoints -- the DB schema exists as the persistence layer
for a production deployment (caching quotes, storing computed KPIs/scores/
risk snapshots over time for trend charts, watchlists, alerts, backtests).
Wiring the ingestion service (`app/realtime/ws_manager.py`'s `realtime_loop`)
to also write into these tables, and having the API read history from
Postgres instead of re-deriving it from the provider on every request, is
the next step for a production deployment.

## Migrations

For anything beyond local development, replace `init_db.py` with Alembic:

```bash
pip install alembic  # already in requirements.txt
alembic init database/migrations
# configure alembic.ini's sqlalchemy.url from DATABASE_URL, then:
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

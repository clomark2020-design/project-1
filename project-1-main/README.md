# Production-Grade Indian VCP/SEPA Screener

Institutional-style NSE/BSE screener implementing Minervini-inspired SEPA concepts, VCP detection, relative strength ranking, backtesting, alerts, portfolio analytics, historical replay, and auditable scoring.

This repository is a full-stack monorepo:

- `backend/`: FastAPI service, domain logic, database schema, workers, and tests.
- `frontend/`: Next.js operator console with dashboard, watchlist, rankings, signals, stock detail, backtests, and admin pages.
- `infra/`: deployment notes, monitoring, and backup runbooks.
- `data/`: small deterministic fixtures for local validation.

## Quick Start

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Services:

- API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Frontend: `http://localhost:3000`
- Postgres: `localhost:5432`
- Redis: `localhost:6379`

## Local Backend Without Docker

```powershell
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Run tests:

```powershell
cd backend
python -m unittest discover -s tests
```

## Local Frontend Without Docker

```powershell
cd frontend
npm install
npm run dev
```

## What Is Implemented

- Configurable SEPA trend-template filters.
- Relative strength calculations using 3M, 6M, and 12M weighted returns.
- VCP contraction detection with volume dry-up and pivot identification.
- Composite ranking with auditable factor breakdowns.
- Historical replay API and backtest simulation entry points.
- Alert provider abstraction for email, Telegram, and webhooks.
- PostgreSQL schema for symbols, prices, fundamentals, ownership, scans, VCP patterns, signals, alerts, backtests, users, and audit logs.
- Celery-compatible worker tasks.
- Next.js pages for Dashboard, Watchlist, Buy Signals, Stock Detail, Backtests, Rankings, and Admin.
- Docker Compose for API, worker, frontend, Postgres, and Redis.

## Data Notes

The repository ships with synthetic sample data under `data/fixtures/` so tests and demos are deterministic. Production market data adapters should normalize:

- Daily OHLCV.
- Corporate actions, splits, and bonuses.
- Quarterly and annual fundamentals.
- Ownership data.
- Index membership and sector classifications.

All scores are designed to be reproducible for a historical `as_of` date.

## Compliance

This project is research software, not investment advice. Live trading, regulated advice, broker integration, and real-money execution require additional controls, approvals, and jurisdiction-specific compliance review.

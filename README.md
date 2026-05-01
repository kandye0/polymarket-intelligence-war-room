# Polymarket Intelligence War Room

Portfolio project: realtime AI-assisted intelligence system for prediction-market monitoring, evidence gathering, anomaly detection, and paper-trading simulation.

The hard constraint is zero paid infrastructure. The app must run locally first, then optionally support free Oracle/APEX deployment paths.

## Product Idea

The system watches Polymarket markets, detects interesting changes, gathers external context, and produces explainable intelligence briefs. It does not trade real money. It simulates decisions through a paper-trading layer so the project can demonstrate analysis quality without financial risk.

## What Makes It Portfolio-Strong

- Realtime ingestion from market data APIs and WebSockets.
- Agent-style analysis pipeline instead of a static dashboard.
- Evidence-based reasoning with source tracking and audit trail.
- SQL/data-model-heavy backend suitable for Oracle/APEX discussion.
- Modern UI "war room" experience for recruiters and technical interviewers.
- Paper-trading and backtesting, which turns opinions into measurable results.

## Zero-Cost Architecture

Primary local stack:

- Frontend: React + TypeScript + Vite.
- Backend API: Python FastAPI.
- Workers: Python async workers for ingestion and agent jobs.
- Database: SQLite for local MVP, with schema kept portable for Oracle later.
- Queue: in-process scheduler first, optional Redis later only if free/local.
- LLM: pluggable provider. Start with rule-based agents and local/small-model compatible interfaces so the app can run without paid API calls.

Optional Oracle/APEX track:

- Oracle Database Free locally, or OCI Always Free if available.
- APEX as an enterprise-style dashboard on top of the same normalized data model.
- Python workers remain outside APEX. APEX is the cockpit, not the agent engine.

## MVP Scope

1. Ingest market list and current prices.
2. Track price/volume/spread changes over time.
3. Detect anomalies and generate alerts.
4. Show a War Room dashboard with ranked markets.
5. Generate an explainable market brief.
6. Simulate paper-trading decisions and show performance.

## Non-Goals

- No real-money trading.
- No paid hosting dependency.
- No paid APEX requirement.
- No hidden reliance on one LLM vendor.
- No scraping that violates source terms.

## Project Structure

```text
docs/
  architecture.md
  roadmap.md
  backlog.md
  apex-strategy.md
  demo-script.md
```

Implementation folders will be added in the first coding sprint:

```text
apps/
  api/
  web/
workers/
  ingestion/
  agents/
packages/
  shared/
```

## Current Status

The first backend slice exists under `apps/api`.

Verified locally:

- local virtual environment created,
- dependencies installed,
- sample market ingestion works,
- SQLite database is created under `data/war_room.db`,
- FastAPI server runs on `http://127.0.0.1:8000`,
- `GET /health` works,
- `GET /markets` works.
- React/Vite frontend runs on `http://127.0.0.1:5173`,
- frontend proxy `GET /api/markets` works.

The live Polymarket Gamma API request timed out from the current local network during the first test, so the project now includes an offline sample ingestion mode. The real API client remains in place.

## Local Commands

Create environment:

```powershell
C:\Users\mario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e apps\api
```

Load offline sample data:

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --source sample
```

Try live Polymarket ingestion:

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --limit 50
```

Try live first, then fallback to sample data if Polymarket is unreachable:

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --source auto --limit 50
```

Run API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn war_room_api.main:app --reload --host 127.0.0.1 --port 8000
```

Install frontend dependencies:

```powershell
cd apps\web
npm install
```

Run frontend:

```powershell
npm run dev
```

Open:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/markets
http://127.0.0.1:5173
```

Shortcut scripts:

```powershell
.\scripts\seed-sample.ps1
.\scripts\dev-backend.ps1
.\scripts\dev-frontend.ps1
.\scripts\test-backend.ps1
```

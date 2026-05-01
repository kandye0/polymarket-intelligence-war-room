# Architecture

## Core Principle

Keep the agent engine outside Oracle APEX. APEX is valuable as a business dashboard, but long-running WebSocket listeners, agent orchestration, external research, and paper-trading loops belong in Python/Node services.

## Zero-Cost Target Architecture

```text
Polymarket REST / WebSocket
        |
        v
Ingestion Worker
        |
        v
Local Database
        |
        +------------------+
        |                  |
        v                  v
Agent Orchestrator     FastAPI Backend
        |                  |
        v                  v
Signals / Briefs       React War Room UI
        |
        v
Paper-Trading Simulator
```

## Components

### Ingestion Worker

Responsibilities:

- Fetch market metadata.
- Subscribe to realtime or near-realtime market updates where available.
- Normalize market, token, price, volume, spread, and event data.
- Store snapshots for historical comparison.

MVP can begin with periodic REST polling. WebSockets are added once the database and dashboard are stable.

### Agent Orchestrator

Responsibilities:

- Pick candidate markets worth analyzing.
- Run specialized agents.
- Store all inputs, outputs, sources, scores, and timestamps.
- Produce explainable briefs rather than opaque recommendations.

Initial agents:

- Market Radar Agent: detects unusual price, volume, or spread movement.
- Evidence Agent: gathers public context for the market.
- Contradiction Agent: compares market movement against evidence.
- Risk Agent: flags liquidity, volatility, and source-quality problems.
- Paper Trader Agent: simulates positions and records results.

### API Backend

Responsibilities:

- Serve dashboard data.
- Expose market details, alerts, briefs, and paper-trading performance.
- Provide a clean interface that React and APEX could both consume.

### War Room UI

Responsibilities:

- Show ranked intelligence alerts.
- Show market detail pages with timeline, signals, and evidence.
- Show paper-trading performance.
- Make agent reasoning auditable.

### Optional APEX Layer

APEX can read from Oracle tables or consume REST endpoints. It should be positioned as an enterprise dashboard variant:

- executive dashboard,
- alert triage queue,
- audit log,
- SQL-heavy reports,
- admin screens.

## Database Portability

Start with SQLite for speed and zero cost, but keep the schema Oracle-friendly:

- explicit primary keys,
- ISO timestamps,
- no SQLite-only tricks in core queries,
- separate migration files,
- normalized tables for markets, snapshots, signals, sources, briefs, and simulated trades.

## Suggested Data Model

```text
markets
market_snapshots
market_events
signals
agent_runs
agent_findings
evidence_sources
briefs
paper_positions
paper_trades
paper_performance_daily
```

## Deployment Modes

### Mode 1: Local Demo

Everything runs on one laptop:

- SQLite file,
- FastAPI server,
- React dev server,
- Python workers.

This is the main development mode.

### Mode 2: Local Oracle Demo

Use Oracle Database Free locally. Keep the same Python workers and API.

### Mode 3: APEX Portfolio Demo

Use either local Oracle Database Free + APEX, or OCI Always Free if available. APEX is optional and should not block the main project.


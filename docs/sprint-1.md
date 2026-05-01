# Sprint 1: Data Foundation

## Goal

Build the first working backend slice:

- fetch public Polymarket market data,
- store normalized market records and snapshots,
- expose them through an API,
- prepare the foundation for alerts and agents.

## Scope

### 1. Backend Scaffold

Create:

```text
apps/api/
  pyproject.toml
  src/war_room_api/
    main.py
    config.py
    db.py
    models.py
    schemas.py
    repositories/
    services/
    routers/
```

Recommended libraries:

- FastAPI,
- Uvicorn,
- SQLAlchemy,
- Alembic,
- httpx,
- pydantic-settings.

### 2. Database

Start with SQLite:

```text
data/war_room.db
```

Initial tables:

- `markets`
- `market_snapshots`
- `ingestion_runs`

### 3. Polymarket Client

Create a client module that can:

- fetch active markets,
- normalize raw responses,
- handle API errors,
- log ingestion statistics.

MVP should use periodic REST polling first. WebSockets come later.

### 4. Ingestion Command

Add a CLI command or script:

```text
python -m war_room_api.ingest markets
```

It should:

- fetch markets,
- upsert market metadata,
- insert latest snapshot values,
- record ingestion run status.

### 5. API Endpoints

Add:

```text
GET /health
GET /markets
GET /markets/{market_id}
GET /markets/{market_id}/snapshots
```

### 6. Verification

Done when:

- ingestion writes rows to SQLite,
- API returns market data,
- errors are logged clearly,
- project can be run from README instructions.

## First Technical Decision

Do not add LLMs yet. The first impressive milestone is live data flowing into a clean dashboard. Agentic logic becomes meaningful only after the data layer is trustworthy.

## Stretch Goal

Add a simple signal:

```text
price_change_1h_abs >= threshold
```

Store it in a `signals` table only if the snapshot history is already working.


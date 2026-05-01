# APEX Strategy

## Decision

Do not build the whole system in APEX.

Build the core system as a local, zero-cost AI/data application. Use APEX as an optional enterprise dashboard layer if it can be done without paid infrastructure.

## Why

APEX is excellent for:

- dashboards,
- reports,
- forms,
- SQL-backed admin panels,
- audit views,
- enterprise demos.

APEX is not the best home for:

- persistent WebSocket listeners,
- autonomous agent loops,
- external research workers,
- realtime ingestion daemons,
- LLM orchestration,
- paper-trading simulation engines.

## Free Options

### Option A: No APEX in MVP

Best for speed. Build React/FastAPI/SQLite first. Explain in portfolio how the schema maps to Oracle/APEX.

### Option B: Oracle Database Free Locally

Good for showing Oracle skill without cloud cost. More setup work, but strong interview material.

### Option C: OCI Always Free

Good if the free tier is available and stable for the account. Avoid making this mandatory because free cloud setup can consume time.

### Option D: apex.oracle.com Workspace

Useful for learning and small demos, but should not be treated as production hosting. Also less suitable for frequent background jobs.

## Recommended Portfolio Story

"I built the intelligence engine in Python because it needs long-running workers and agent orchestration. I kept the data model Oracle-compatible and can expose it through APEX for enterprise users. APEX becomes the operational cockpit, while the AI pipeline remains a separate service."

That story is stronger than "I built another APEX CRUD dashboard."


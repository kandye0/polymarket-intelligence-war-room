# Roadmap

## Phase 0: Project Definition

Goal: turn the idea into a clear portfolio project with strong constraints.

Deliverables:

- zero-cost architecture,
- MVP scope,
- backlog,
- demo story,
- APEX strategy.

Status: in progress.

## Phase 1: Data Foundation

Goal: ingest and store market data.

Deliverables:

- backend project scaffold,
- database migrations,
- market ingestion job,
- market snapshot table,
- basic API endpoints.

Definition of done:

- one command starts ingestion,
- database contains current market data,
- API can return markets and latest snapshots.

## Phase 2: War Room Dashboard

Goal: create the first visual portfolio moment.

Deliverables:

- React UI,
- ranked market table,
- detail drawer/page,
- price and volume timeline,
- alert feed.

Definition of done:

- app looks like a serious intelligence dashboard,
- market changes are visible without reading logs.

## Phase 3: Signal Engine

Goal: detect interesting markets.

Deliverables:

- anomaly detection rules,
- signal scoring,
- alert persistence,
- signal explanations.

Example signals:

- sudden price move,
- unusual volume spike,
- spread compression/expansion,
- stale market with sudden activity,
- market disagreement across related outcomes.

## Phase 4: Agent Briefs

Goal: add agentic analysis without depending on paid LLM calls.

Deliverables:

- agent run table,
- structured brief format,
- evidence/source tracking,
- rule-based briefing fallback,
- optional LLM adapter.

Definition of done:

- each alert has a readable brief explaining what changed, why it matters, and what is uncertain.

## Phase 5: Paper Trading

Goal: make the system measurable.

Deliverables:

- simulated portfolio,
- paper positions,
- entry/exit rules,
- PnL tracking,
- performance dashboard.

Definition of done:

- the project can show whether its signals would have helped historically.

## Phase 6: APEX Variant

Goal: demonstrate Oracle/APEX strength without making APEX the core dependency.

Deliverables:

- Oracle-compatible schema notes,
- optional Oracle migration,
- APEX dashboard plan,
- APEX REST integration plan.

Definition of done:

- you can explain exactly how this maps to APEX in an interview.


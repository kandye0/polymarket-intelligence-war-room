# Backlog

## Sprint 1: Data Foundation

- Create FastAPI app.
- Create SQLite database and migrations.
- Implement market ingestion from Polymarket public endpoints.
- Store markets and snapshots.
- Add `/markets` API endpoint.
- Add `/markets/{id}` API endpoint.
- Add basic logging.
- Add README run instructions.

## Sprint 2: First Dashboard

- Create React + Vite app.
- Add dashboard layout.
- Add market ranking table.
- Add market detail panel.
- Add loading and error states.
- Add basic chart for price history.

## Sprint 3: Signals

- Add signal calculation job.
- Implement price movement signal.
- Implement volume spike signal.
- Implement spread anomaly signal.
- Store signals with score and explanation.
- Add alert feed endpoint.
- Add alert feed UI.

## Sprint 4: Agent Briefs

- Define brief JSON schema.
- Add agent run persistence.
- Implement Market Radar Agent.
- Implement Evidence Agent with source stubs first.
- Implement contradiction checks.
- Add market brief view in UI.

## Sprint 5: Paper Trading

- Define simulated strategy rules.
- Add paper positions and trades.
- Add portfolio performance endpoint.
- Add performance UI.
- Add backtest mode over stored snapshots.

## Sprint 6: Oracle/APEX Track

- Review schema for Oracle compatibility.
- Add Oracle migration notes.
- Create APEX screen plan.
- Build APEX demo only if free environment is available and worth the time.

## Ideas Parking Lot

- Related-market graph.
- News/event timeline.
- Embedding-based evidence search.
- Browser extension for opening a Polymarket market and seeing local intelligence.
- "Explain this move" command palette.
- Valorant/esports market focus if enough markets/data exist.
- Real estate market adaptation as a second domain after the Polymarket MVP.


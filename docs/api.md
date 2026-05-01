# API Map

Base URL:

```text
http://127.0.0.1:8000
```

## Health

```text
GET /health
GET /source-health
```

`/source-health` checks external Polymarket source availability:

- Gamma API,
- CLOB API,
- Data API.

## Ingestion

```text
GET /ingestion-runs
```

Shows successful and failed ingestion attempts. Live Polymarket failures are recorded here instead of disappearing into terminal logs.

## Markets

```text
GET /markets
GET /markets/{market_id}
GET /markets/{market_id}/snapshots
GET /markets/{market_id}/signals
```

## Signals

```text
GET /signals
GET /signals/markets/{market_id}
```

Signals are deterministic and generated from snapshots:

- high volume,
- active market,
- knife-edge probability,
- uncertain market,
- wide spread,
- low-liquidity risk,
- price move,
- price breakout,
- volume surge.

## Briefs

```text
GET /briefs
GET /briefs/markets/{market_id}/latest
```

Briefs are deterministic non-LLM agent outputs for now. They include:

- summary,
- thesis,
- risk level,
- confidence,
- recommended action.

## Paper Trading

```text
GET /paper/positions
GET /paper/performance
```

Paper trading is simulation-only:

- no real-money trading,
- no API keys,
- no order placement.

## Agent Audit Trail

```text
GET /agent-runs
GET /agent-runs/markets/{market_id}
```

Audit trail records what the deterministic agent saw and produced.


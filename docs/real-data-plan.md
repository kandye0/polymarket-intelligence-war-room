# Real Data Plan

Current local network status:

- DNS for Polymarket domains resolves.
- TCP connection to `gamma-api.polymarket.com:443` fails.
- TCP connection to `clob.polymarket.com:443` fails.
- App-level checks return `ConnectTimeout`.

Until connectivity is fixed, development should continue through:

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --source auto
```

This preserves a failed live ingestion attempt and then falls back to sample data.

## Current Source Modes

```text
--source polymarket
```

Calls live Gamma API only. Fails if Polymarket is unreachable.

```text
--source sample
```

Uses built-in realistic sample history.

```text
--source auto
```

Tries live Gamma API first. If it fails, records the failed run and ingests sample data.

## Connectivity Checklist

When switching networks or VPN:

1. Open:

```text
http://127.0.0.1:8000/source-health
```

2. Confirm at least `gamma` is `ok`.

3. Run:

```powershell
.\.venv\Scripts\python.exe -m war_room_api.ingest markets --source polymarket --limit 5
```

4. Inspect:

```text
http://127.0.0.1:8000/ingestion-runs
http://127.0.0.1:8000/markets
```

## Real Data Work Items

Once Gamma API is reachable:

- inspect actual market response shape,
- verify `outcomePrices`, `volume`, `liquidity`, `conditionId`, and `endDate`,
- adjust normalization if fields differ,
- add tests with saved real response fixtures.

Once CLOB API is reachable:

- add orderbook endpoint client,
- store bid/ask snapshots,
- calculate real spread from orderbook instead of outcome price difference,
- add market depth and liquidity signals.

Once WebSocket is reachable:

- add async listener worker,
- persist realtime market events,
- add reconnect/backoff logic,
- add heartbeat status.


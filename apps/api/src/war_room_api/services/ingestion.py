from sqlalchemy.orm import Session

from war_room_api.models import IngestionRun
from war_room_api.polymarket import PolymarketGammaClient, normalize_market
from war_room_api.repositories.agent_runs import add_agent_run
from war_room_api.repositories.briefs import add_brief
from war_room_api.repositories.markets import add_snapshot, previous_snapshot_query, upsert_market
from war_room_api.repositories.signals import add_signal
from war_room_api.sample_data import SAMPLE_MARKETS, sample_market_history
from war_room_api.services.agent_runs import build_brief_agent_run
from war_room_api.services.briefs import build_market_brief
from war_room_api.services.paper import maybe_open_position, update_open_positions
from war_room_api.services.signals import build_snapshot_signals
from war_room_api.time import utc_now

IngestionSource = str


async def ingest_markets(
    session: Session,
    limit: int = 100,
    offline_sample: bool = False,
    source: IngestionSource | None = None,
) -> IngestionRun:
    resolved_source = source or ("sample" if offline_sample else "polymarket")
    if resolved_source == "auto":
        try:
            return await ingest_markets(session, limit=limit, source="polymarket")
        except Exception:
            return await ingest_markets(session, limit=limit, source="sample")
    if resolved_source not in {"sample", "polymarket"}:
        raise ValueError(f"Unsupported ingestion source: {resolved_source}")

    run_source = "sample_data" if resolved_source == "sample" else "polymarket_gamma"
    run = IngestionRun(source=run_source, status="running")
    session.add(run)
    session.commit()
    session.refresh(run)

    try:
        if resolved_source == "sample":
            raw_markets = sample_market_history(limit) or SAMPLE_MARKETS[:limit]
        else:
            client = PolymarketGammaClient()
            raw_markets = await client.fetch_markets(limit=limit)
        written = 0
        for raw in raw_markets:
            normalized = normalize_market(raw)
            market = upsert_market(session, normalized)
            snapshot = add_snapshot(session, normalized["id"], normalized["snapshot"])
            session.flush()
            previous_snapshot = session.execute(previous_snapshot_query(snapshot)).scalar_one_or_none()
            update_open_positions(session, snapshot)
            signal_values_list = build_snapshot_signals(snapshot, previous_snapshot)
            for signal_values in signal_values_list:
                add_signal(session, signal_values)
            brief_values = build_market_brief(market, snapshot, signal_values_list)
            add_brief(session, brief_values)
            add_agent_run(
                session,
                build_brief_agent_run(market, snapshot, signal_values_list, brief_values),
            )
            maybe_open_position(session, market, snapshot, signal_values_list, brief_values)
            written += 1

        run.status = "success"
        run.rows_seen = len(raw_markets)
        run.rows_written = written
        run.finished_at = utc_now()
        session.commit()
    except Exception as exc:
        session.rollback()
        run.status = "failed"
        run.error_message = str(exc) or exc.__class__.__name__
        run.finished_at = utc_now()
        session.add(run)
        session.commit()
        raise

    session.refresh(run)
    return run

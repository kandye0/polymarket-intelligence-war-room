from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from war_room_api.models import Market, MarketSnapshot


def upsert_market(session: Session, normalized: dict) -> Market:
    market = session.get(Market, normalized["id"])
    values = {
        "question": normalized["question"],
        "slug": normalized["slug"],
        "condition_id": normalized["condition_id"],
        "category": normalized["category"],
        "active": normalized["active"],
        "closed": normalized["closed"],
        "end_date": normalized["end_date"],
        "raw_json": normalized["raw_json"],
    }
    if market is None:
        market = Market(id=normalized["id"], **values)
        session.add(market)
    else:
        for key, value in values.items():
            setattr(market, key, value)
    return market


def add_snapshot(session: Session, market_id: str, snapshot: dict) -> MarketSnapshot:
    snapshot = {key: value for key, value in snapshot.items() if value is not None}
    db_snapshot = MarketSnapshot(market_id=market_id, **snapshot)
    session.add(db_snapshot)
    return db_snapshot


def list_markets_query() -> Select:
    return select(Market).where(Market.active.is_(True)).order_by(Market.updated_at.desc())


def latest_snapshot_query(market_id: str) -> Select:
    return (
        select(MarketSnapshot)
        .where(MarketSnapshot.market_id == market_id)
        .order_by(desc(MarketSnapshot.captured_at), desc(MarketSnapshot.id))
        .limit(1)
    )


def previous_snapshot_query(snapshot: MarketSnapshot) -> Select:
    return (
        select(MarketSnapshot)
        .where(
            MarketSnapshot.market_id == snapshot.market_id,
            MarketSnapshot.id != snapshot.id,
            MarketSnapshot.captured_at < snapshot.captured_at,
        )
        .order_by(desc(MarketSnapshot.captured_at), desc(MarketSnapshot.id))
        .limit(1)
    )


def snapshots_query(market_id: str, limit: int = 100) -> Select:
    return (
        select(MarketSnapshot)
        .where(MarketSnapshot.market_id == market_id)
        .order_by(desc(MarketSnapshot.captured_at), desc(MarketSnapshot.id))
        .limit(limit)
    )

from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from war_room_api.models import Signal


def add_signal(session: Session, values: dict) -> Signal:
    existing = session.execute(
        select(Signal).where(
            Signal.snapshot_id == values["snapshot_id"],
            Signal.kind == values["kind"],
        )
    ).scalar_one_or_none()
    if existing is not None:
        return existing
    signal = Signal(**values)
    session.add(signal)
    return signal


def list_signals_query(limit: int = 50) -> Select:
    return (
        select(Signal)
        .order_by(desc(Signal.score), desc(Signal.created_at), desc(Signal.id))
        .limit(limit)
    )


def market_signals_query(market_id: str, limit: int = 25) -> Select:
    return (
        select(Signal)
        .where(Signal.market_id == market_id)
        .order_by(desc(Signal.score), desc(Signal.created_at), desc(Signal.id))
        .limit(limit)
    )

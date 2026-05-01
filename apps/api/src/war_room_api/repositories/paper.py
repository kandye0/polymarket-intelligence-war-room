from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from war_room_api.models import PaperPosition


def add_position(session: Session, values: dict) -> PaperPosition:
    position = PaperPosition(**values)
    session.add(position)
    return position


def open_positions_for_market_query(market_id: str) -> Select:
    return (
        select(PaperPosition)
        .where(PaperPosition.market_id == market_id, PaperPosition.status == "open")
        .order_by(desc(PaperPosition.opened_at), desc(PaperPosition.id))
    )


def list_positions_query(limit: int = 100) -> Select:
    return (
        select(PaperPosition)
        .order_by(desc(PaperPosition.updated_at), desc(PaperPosition.id))
        .limit(limit)
    )


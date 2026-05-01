from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from war_room_api.models import Brief


def add_brief(session: Session, values: dict) -> Brief:
    brief = Brief(**values)
    session.add(brief)
    return brief


def latest_market_brief_query(market_id: str) -> Select:
    return (
        select(Brief)
        .where(Brief.market_id == market_id)
        .order_by(desc(Brief.created_at), desc(Brief.id))
        .limit(1)
    )


def list_briefs_query(limit: int = 50) -> Select:
    return select(Brief).order_by(desc(Brief.created_at), desc(Brief.id)).limit(limit)


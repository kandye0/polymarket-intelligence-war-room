from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from war_room_api.models import AgentRun


def add_agent_run(session: Session, values: dict) -> AgentRun:
    run = AgentRun(**values)
    session.add(run)
    return run


def list_agent_runs_query(limit: int = 100) -> Select:
    return (
        select(AgentRun)
        .order_by(desc(AgentRun.finished_at), desc(AgentRun.id))
        .limit(limit)
    )


def market_agent_runs_query(market_id: str, limit: int = 50) -> Select:
    return (
        select(AgentRun)
        .where(AgentRun.market_id == market_id)
        .order_by(desc(AgentRun.finished_at), desc(AgentRun.id))
        .limit(limit)
    )


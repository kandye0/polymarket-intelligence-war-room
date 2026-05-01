from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from war_room_api.db import get_session
from war_room_api.models import Market
from war_room_api.repositories.agent_runs import list_agent_runs_query, market_agent_runs_query
from war_room_api.schemas import AgentRunOut

router = APIRouter(prefix="/agent-runs", tags=["agent-runs"])


def _run_out(run) -> AgentRunOut:
    return AgentRunOut.model_validate(run).model_copy(
        update={"market_question": run.market.question if run.market else None}
    )


@router.get("", response_model=list[AgentRunOut])
def list_agent_runs(
    limit: int = Query(default=100, ge=1, le=250),
    session: Session = Depends(get_session),
) -> list[AgentRunOut]:
    runs = session.execute(list_agent_runs_query(limit)).scalars().all()
    return [_run_out(run) for run in runs]


@router.get("/markets/{market_id}", response_model=list[AgentRunOut])
def list_market_agent_runs(
    market_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    session: Session = Depends(get_session),
) -> list[AgentRunOut]:
    if session.get(Market, market_id) is None:
        raise HTTPException(status_code=404, detail="Market not found")
    runs = session.execute(market_agent_runs_query(market_id, limit)).scalars().all()
    return [_run_out(run) for run in runs]


from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from war_room_api.db import get_session
from war_room_api.repositories.paper import list_positions_query
from war_room_api.schemas import PaperPerformanceOut, PaperPositionOut

router = APIRouter(prefix="/paper", tags=["paper"])


def _position_out(position) -> PaperPositionOut:
    return PaperPositionOut.model_validate(position).model_copy(
        update={"market_question": position.market.question if position.market else None}
    )


@router.get("/positions", response_model=list[PaperPositionOut])
def list_positions(
    limit: int = Query(default=100, ge=1, le=250),
    session: Session = Depends(get_session),
) -> list[PaperPositionOut]:
    positions = session.execute(list_positions_query(limit)).scalars().all()
    return [_position_out(position) for position in positions]


@router.get("/performance", response_model=PaperPerformanceOut)
def get_performance(session: Session = Depends(get_session)) -> PaperPerformanceOut:
    positions = session.execute(list_positions_query(500)).scalars().all()
    open_positions = [position for position in positions if position.status == "open"]
    closed_positions = [position for position in positions if position.status == "closed"]
    total_notional = round(sum(position.notional for position in open_positions), 2)
    unrealized_pnl = round(sum(position.unrealized_pnl for position in open_positions), 2)
    realized_pnl = round(sum(position.unrealized_pnl for position in closed_positions), 2)
    all_notional = round(sum(position.notional for position in positions), 2)
    total_pnl = round(unrealized_pnl + realized_pnl, 2)
    winning_closed = [position for position in closed_positions if position.unrealized_pnl > 0]
    win_rate_pct = (
        round((len(winning_closed) / len(closed_positions)) * 100, 2)
        if closed_positions
        else 0.0
    )
    max_drawdown = round(
        min([position.unrealized_pnl for position in positions] + [0.0]),
        2,
    )
    average_return_pct = (
        round((total_pnl / all_notional) * 100, 2) if all_notional else 0.0
    )
    return PaperPerformanceOut(
        open_positions=len(open_positions),
        closed_positions=len(closed_positions),
        total_notional=total_notional,
        unrealized_pnl=unrealized_pnl,
        realized_pnl=realized_pnl,
        total_pnl=total_pnl,
        average_return_pct=average_return_pct,
        win_rate_pct=win_rate_pct,
        max_drawdown=max_drawdown,
    )

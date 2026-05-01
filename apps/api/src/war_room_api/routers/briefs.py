from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from war_room_api.db import get_session
from war_room_api.models import Market
from war_room_api.repositories.briefs import latest_market_brief_query, list_briefs_query
from war_room_api.schemas import BriefOut

router = APIRouter(prefix="/briefs", tags=["briefs"])


def _brief_out(brief) -> BriefOut:
    return BriefOut.model_validate(brief).model_copy(
        update={"market_question": brief.market.question if brief.market else None}
    )


@router.get("", response_model=list[BriefOut])
def list_briefs(
    limit: int = Query(default=50, ge=1, le=250),
    session: Session = Depends(get_session),
) -> list[BriefOut]:
    briefs = session.execute(list_briefs_query(limit)).scalars().all()
    return [_brief_out(brief) for brief in briefs]


@router.get("/markets/{market_id}/latest", response_model=BriefOut)
def get_latest_market_brief(
    market_id: str,
    session: Session = Depends(get_session),
) -> BriefOut:
    if session.get(Market, market_id) is None:
        raise HTTPException(status_code=404, detail="Market not found")
    brief = session.execute(latest_market_brief_query(market_id)).scalar_one_or_none()
    if brief is None:
        raise HTTPException(status_code=404, detail="Brief not found")
    return _brief_out(brief)


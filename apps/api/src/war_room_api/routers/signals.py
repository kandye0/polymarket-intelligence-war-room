from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from war_room_api.db import get_session
from war_room_api.models import Market
from war_room_api.repositories.signals import list_signals_query, market_signals_query
from war_room_api.schemas import SignalOut

router = APIRouter(prefix="/signals", tags=["signals"])


def _dedupe_active_signals(signals, limit: int):
    active = []
    seen = set()
    for signal in signals:
        key = (signal.market_id, signal.kind)
        if key in seen:
            continue
        seen.add(key)
        active.append(signal)
        if len(active) >= limit:
            break
    return active


def _signal_out(signal) -> SignalOut:
    market_question = signal.market.question if signal.market else None
    return SignalOut.model_validate(signal).model_copy(
        update={"market_question": market_question}
    )


@router.get("", response_model=list[SignalOut])
def list_signals(
    limit: int = Query(default=50, ge=1, le=250),
    session: Session = Depends(get_session),
) -> list[SignalOut]:
    signals = session.execute(list_signals_query(limit * 5)).scalars().all()
    return [_signal_out(signal) for signal in _dedupe_active_signals(signals, limit)]


@router.get("/markets/{market_id}", response_model=list[SignalOut])
def list_market_signals(
    market_id: str,
    limit: int = Query(default=25, ge=1, le=100),
    session: Session = Depends(get_session),
) -> list[SignalOut]:
    if session.get(Market, market_id) is None:
        raise HTTPException(status_code=404, detail="Market not found")
    signals = session.execute(market_signals_query(market_id, limit * 5)).scalars().all()
    return [_signal_out(signal) for signal in _dedupe_active_signals(signals, limit)]

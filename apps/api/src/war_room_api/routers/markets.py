from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from war_room_api.db import get_session
from war_room_api.models import Market
from war_room_api.repositories.markets import (
    latest_snapshot_query,
    list_markets_query,
    snapshots_query,
)
from war_room_api.repositories.signals import market_signals_query
from war_room_api.schemas import MarketOut, MarketSnapshotOut, SignalOut

router = APIRouter(prefix="/markets", tags=["markets"])


def _dedupe_market_signals(signals, limit: int):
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


def _market_out(session: Session, market: Market) -> MarketOut:
    latest = session.execute(latest_snapshot_query(market.id)).scalar_one_or_none()
    return MarketOut.model_validate(market).model_copy(update={"latest_snapshot": latest})


@router.get("", response_model=list[MarketOut])
def list_markets(
    limit: int = Query(default=50, ge=1, le=250),
    session: Session = Depends(get_session),
) -> list[MarketOut]:
    markets = session.execute(list_markets_query().limit(limit)).scalars().all()
    return [_market_out(session, market) for market in markets]


@router.get("/{market_id}", response_model=MarketOut)
def get_market(market_id: str, session: Session = Depends(get_session)) -> MarketOut:
    market = session.get(Market, market_id)
    if market is None:
        raise HTTPException(status_code=404, detail="Market not found")
    return _market_out(session, market)


@router.get("/{market_id}/snapshots", response_model=list[MarketSnapshotOut])
def get_market_snapshots(
    market_id: str,
    limit: int = Query(default=100, ge=1, le=500),
    session: Session = Depends(get_session),
) -> list[MarketSnapshotOut]:
    if session.get(Market, market_id) is None:
        raise HTTPException(status_code=404, detail="Market not found")
    snapshots = session.execute(snapshots_query(market_id, limit)).scalars().all()
    return [MarketSnapshotOut.model_validate(snapshot) for snapshot in snapshots]


@router.get("/{market_id}/signals", response_model=list[SignalOut])
def get_market_signals(
    market_id: str,
    limit: int = Query(default=25, ge=1, le=100),
    session: Session = Depends(get_session),
) -> list[SignalOut]:
    if session.get(Market, market_id) is None:
        raise HTTPException(status_code=404, detail="Market not found")
    signals = session.execute(market_signals_query(market_id, limit * 5)).scalars().all()
    return [
        SignalOut.model_validate(signal).model_copy(
            update={"market_question": signal.market.question if signal.market else None}
        )
        for signal in _dedupe_market_signals(signals, limit)
    ]

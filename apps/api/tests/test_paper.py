from datetime import datetime, timedelta

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from war_room_api.db import Base
from war_room_api.models import Market, MarketSnapshot, PaperPosition
from war_room_api.services.paper import maybe_open_position, update_open_positions


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def add_market(session):
    market = Market(
        id="market-1",
        question="Will the test market move?",
        active=True,
        closed=False,
        raw_json="{}",
    )
    session.add(market)
    session.flush()
    return market


def add_snapshot(session, snapshot_id: int, yes: float) -> MarketSnapshot:
    snapshot = MarketSnapshot(
        id=snapshot_id,
        market_id="market-1",
        best_yes_price=yes,
        best_no_price=round(1 - yes, 4),
        volume=500_000,
        liquidity=120_000,
        spread=abs(yes - (1 - yes)),
        captured_at=datetime(2026, 5, 1, 12, 0) + timedelta(minutes=snapshot_id),
    )
    session.add(snapshot)
    session.flush()
    return snapshot


def test_opens_paper_position_for_interesting_liquid_market() -> None:
    session = make_session()
    market = add_market(session)
    snapshot = add_snapshot(session, 1, 0.54)

    maybe_open_position(
        session,
        market,
        snapshot,
        [{"kind": "knife_edge"}],
        {"risk_level": "high", "confidence": 80},
    )

    position = session.execute(select(PaperPosition)).scalar_one()
    assert position.status == "open"
    assert position.side == "YES"
    assert position.notional == 100.0


def test_closes_position_after_take_profit() -> None:
    session = make_session()
    market = add_market(session)
    entry_snapshot = add_snapshot(session, 1, 0.54)
    maybe_open_position(
        session,
        market,
        entry_snapshot,
        [{"kind": "knife_edge"}],
        {"risk_level": "high", "confidence": 80},
    )

    exit_snapshot = add_snapshot(session, 2, 0.62)
    update_open_positions(session, exit_snapshot)

    position = session.execute(select(PaperPosition)).scalar_one()
    assert position.status == "closed"
    assert position.unrealized_pnl > 12


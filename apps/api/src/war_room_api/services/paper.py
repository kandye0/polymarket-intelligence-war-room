from sqlalchemy.orm import Session

from war_room_api.models import Market, MarketSnapshot
from war_room_api.repositories.paper import add_position, open_positions_for_market_query

PAPER_NOTIONAL = 100.0
TAKE_PROFIT_PCT = 12.0
STOP_LOSS_PCT = -8.0


def _price_for_side(snapshot: MarketSnapshot, side: str) -> float | None:
    if side == "YES":
        return snapshot.best_yes_price
    return snapshot.best_no_price


def update_open_positions(session: Session, snapshot: MarketSnapshot) -> None:
    positions = session.execute(open_positions_for_market_query(snapshot.market_id)).scalars().all()
    for position in positions:
        current_price = _price_for_side(snapshot, position.side)
        if current_price is None:
            continue
        position.current_price = current_price
        position.unrealized_pnl = round((current_price - position.entry_price) * position.quantity, 2)
        return_pct = (position.unrealized_pnl / position.notional) * 100 if position.notional else 0
        if return_pct >= TAKE_PROFIT_PCT or return_pct <= STOP_LOSS_PCT:
            position.status = "closed"


def maybe_open_position(
    session: Session,
    market: Market,
    snapshot: MarketSnapshot,
    signal_values: list[dict],
    brief_values: dict,
) -> None:
    if session.execute(open_positions_for_market_query(market.id)).first() is not None:
        return

    yes = snapshot.best_yes_price
    liquidity = snapshot.liquidity or 0
    if yes is None or liquidity < 75_000:
        return

    signal_kinds = {signal["kind"] for signal in signal_values}
    if "wide_spread" in signal_kinds:
        return
    if not (0.45 <= yes <= 0.58 or "high_volume" in signal_kinds):
        return

    side = "YES" if yes <= 0.58 else "NO"
    entry_price = _price_for_side(snapshot, side)
    if entry_price is None or entry_price <= 0:
        return

    quantity = round(PAPER_NOTIONAL / entry_price, 4)
    rationale = (
        f"Paper-only entry from deterministic agent. Signals: "
        f"{', '.join(sorted(signal_kinds)) or 'none'}. "
        f"Brief risk={brief_values['risk_level']}, confidence={brief_values['confidence']}."
    )
    add_position(
        session,
        {
            "market_id": market.id,
            "snapshot_id": snapshot.id,
            "side": side,
            "status": "open",
            "entry_price": entry_price,
            "current_price": entry_price,
            "quantity": quantity,
            "notional": PAPER_NOTIONAL,
            "unrealized_pnl": 0.0,
            "rationale": rationale,
            "opened_at": snapshot.captured_at,
        },
    )

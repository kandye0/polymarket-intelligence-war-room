from datetime import datetime

from war_room_api.models import MarketSnapshot
from war_room_api.services.signals import build_snapshot_signals


def snapshot(
    snapshot_id: int,
    yes: float,
    volume: float,
    liquidity: float = 100_000,
) -> MarketSnapshot:
    return MarketSnapshot(
        id=snapshot_id,
        market_id="market-1",
        best_yes_price=yes,
        best_no_price=round(1 - yes, 4),
        volume=volume,
        liquidity=liquidity,
        spread=abs(yes - (1 - yes)),
        captured_at=datetime(2026, 5, 1, 12, snapshot_id),
    )


def test_detects_price_move_from_previous_snapshot() -> None:
    previous = snapshot(1, yes=0.50, volume=100_000)
    current = snapshot(2, yes=0.56, volume=120_000)

    signals = build_snapshot_signals(current, previous)

    assert any(signal["kind"] == "price_move" for signal in signals)


def test_detects_volume_surge_from_previous_snapshot() -> None:
    previous = snapshot(1, yes=0.52, volume=100_000)
    current = snapshot(2, yes=0.53, volume=180_000)

    signals = build_snapshot_signals(current, previous)

    assert any(signal["kind"] == "volume_surge" for signal in signals)


def test_flags_knife_edge_probability() -> None:
    current = snapshot(1, yes=0.49, volume=100_000)

    signals = build_snapshot_signals(current)

    assert any(signal["kind"] == "knife_edge" for signal in signals)


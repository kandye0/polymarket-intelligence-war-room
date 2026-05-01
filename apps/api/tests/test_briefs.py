from datetime import datetime

from war_room_api.models import Market, MarketSnapshot
from war_room_api.services.briefs import build_market_brief


def test_brief_uses_signal_risk_and_confidence() -> None:
    market = Market(
        id="market-1",
        question="Will this test pass?",
        active=True,
        closed=False,
        raw_json="{}",
    )
    snapshot = MarketSnapshot(
        id=1,
        market_id="market-1",
        best_yes_price=0.51,
        best_no_price=0.49,
        volume=500_000,
        liquidity=120_000,
        spread=0.02,
        captured_at=datetime(2026, 5, 1, 12, 0),
    )
    signals = [
        {
            "title": "Knife-edge probability",
            "severity": "critical",
            "kind": "knife_edge",
        }
    ]

    brief = build_market_brief(market, snapshot, signals)

    assert brief["risk_level"] == "high"
    assert brief["confidence"] >= 50
    assert "YES is priced at 51.0%" in brief["summary"]


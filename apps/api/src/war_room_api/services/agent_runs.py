from war_room_api.models import Market, MarketSnapshot
from war_room_api.time import utc_now


def build_brief_agent_run(
    market: Market,
    snapshot: MarketSnapshot,
    signal_values: list[dict],
    brief_values: dict,
) -> dict:
    started_at = utc_now()
    signal_kinds = ", ".join(signal["kind"] for signal in signal_values) or "none"
    output = (
        f"{brief_values['risk_level']} risk, confidence "
        f"{brief_values['confidence']}/100, action: {brief_values['recommended_action']}"
    )
    finished_at = utc_now()
    return {
        "market_id": market.id,
        "snapshot_id": snapshot.id,
        "agent_name": "DeterministicBriefAgent",
        "status": "success",
        "input_summary": (
            f"YES={snapshot.best_yes_price}, volume={snapshot.volume}, "
            f"liquidity={snapshot.liquidity}, signals={signal_kinds}"
        ),
        "output_summary": output,
        "duration_ms": max(1, int((finished_at - started_at).total_seconds() * 1000)),
        "started_at": started_at,
        "finished_at": finished_at,
    }

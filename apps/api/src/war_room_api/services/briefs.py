from war_room_api.models import Market, MarketSnapshot


def _risk_level(signal_values: list[dict]) -> str:
    if any(signal["severity"] == "critical" for signal in signal_values):
        return "high"
    if any(signal["severity"] == "high" for signal in signal_values):
        return "medium"
    return "low"


def _confidence(snapshot: MarketSnapshot, signal_values: list[dict]) -> int:
    liquidity = snapshot.liquidity or 0
    volume = snapshot.volume or 0
    liquidity_score = min(30, int(liquidity / 10_000))
    volume_score = min(35, int(volume / 50_000))
    signal_score = min(25, len(signal_values) * 8)
    return max(35, min(90, 30 + liquidity_score + volume_score + signal_score))


def build_market_brief(
    market: Market, snapshot: MarketSnapshot, signal_values: list[dict]
) -> dict:
    yes = snapshot.best_yes_price
    yes_text = "unknown" if yes is None else f"{round(yes * 100, 1)}%"
    signal_titles = [signal["title"] for signal in signal_values]
    risk = _risk_level(signal_values)
    confidence = _confidence(snapshot, signal_values)

    if not signal_titles:
        signal_text = "No priority signals were detected for this snapshot."
        action = "Monitor passively"
    else:
        signal_text = ", ".join(signal_titles)
        action = "Review evidence before any simulated position"

    if yes is None:
        thesis = "The market lacks a usable YES price, so the agent cannot form a directional read."
    elif 0.45 <= yes <= 0.55:
        thesis = "The market is near an even split, so new evidence can move the price sharply."
    elif yes > 0.65:
        thesis = "The market currently leans strongly toward YES, so the main question is whether the price is overconfident."
    elif yes < 0.35:
        thesis = "The market currently leans strongly toward NO, so the agent should look for evidence contradicting that consensus."
    else:
        thesis = "The market has a moderate lean, leaving room for evidence-driven repricing."

    summary = (
        f"YES is priced at {yes_text}. Active signal set: {signal_text}. "
        f"Risk level is {risk}, with deterministic confidence {confidence}/100."
    )

    return {
        "market_id": market.id,
        "snapshot_id": snapshot.id,
        "title": f"Agent brief: {market.question[:120]}",
        "summary": summary,
        "thesis": thesis,
        "risk_level": risk,
        "confidence": confidence,
        "recommended_action": action,
    }


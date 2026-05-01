from war_room_api.models import MarketSnapshot


def _severity(score: int) -> str:
    if score >= 80:
        return "critical"
    if score >= 60:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def build_snapshot_signals(
    snapshot: MarketSnapshot, previous_snapshot: MarketSnapshot | None = None
) -> list[dict]:
    signals: list[dict] = []
    yes_price = snapshot.best_yes_price
    volume = snapshot.volume or 0
    liquidity = snapshot.liquidity or 0
    spread = snapshot.spread

    if previous_snapshot and yes_price is not None and previous_snapshot.best_yes_price is not None:
        price_delta = yes_price - previous_snapshot.best_yes_price
        abs_delta = abs(price_delta)
        if abs_delta >= 0.08:
            score = min(95, 72 + int(abs_delta * 100))
            direction = "up" if price_delta > 0 else "down"
            signals.append(
                {
                    "market_id": snapshot.market_id,
                    "snapshot_id": snapshot.id,
                    "kind": "price_breakout",
                    "severity": _severity(score),
                    "score": score,
                    "title": "Price breakout",
                    "explanation": f"YES moved {direction} by {round(abs_delta * 100, 1)} percentage points since the previous snapshot.",
                }
            )
        elif abs_delta >= 0.04:
            score = min(70, 46 + int(abs_delta * 100))
            direction = "up" if price_delta > 0 else "down"
            signals.append(
                {
                    "market_id": snapshot.market_id,
                    "snapshot_id": snapshot.id,
                    "kind": "price_move",
                    "severity": _severity(score),
                    "score": score,
                    "title": "Meaningful price move",
                    "explanation": f"YES moved {direction} by {round(abs_delta * 100, 1)} percentage points since the previous snapshot.",
                }
            )

    if previous_snapshot and snapshot.volume is not None and previous_snapshot.volume:
        volume_delta = snapshot.volume - previous_snapshot.volume
        volume_delta_pct = volume_delta / previous_snapshot.volume
        if volume_delta > 0 and (volume_delta >= 150_000 or volume_delta_pct >= 0.25):
            score = min(88, 55 + int(volume_delta_pct * 50))
            signals.append(
                {
                    "market_id": snapshot.market_id,
                    "snapshot_id": snapshot.id,
                    "kind": "volume_surge",
                    "severity": _severity(score),
                    "score": score,
                    "title": "Volume surge",
                    "explanation": f"Volume increased by ${round(volume_delta):,} since the previous snapshot.",
                }
            )

    if volume >= 1_000_000:
        score = min(95, 70 + int(volume / 250_000))
        signals.append(
            {
                "market_id": snapshot.market_id,
                "snapshot_id": snapshot.id,
                "kind": "high_volume",
                "severity": _severity(score),
                "score": score,
                "title": "High-volume market",
                "explanation": "Market volume is high enough to deserve priority monitoring.",
            }
        )
    elif volume >= 250_000:
        score = min(75, 45 + int(volume / 50_000))
        signals.append(
            {
                "market_id": snapshot.market_id,
                "snapshot_id": snapshot.id,
                "kind": "active_market",
                "severity": _severity(score),
                "score": score,
                "title": "Active market",
                "explanation": "Market has meaningful trading activity for an MVP radar pass.",
            }
        )

    if yes_price is not None:
        distance_from_even = abs(yes_price - 0.5)
        if distance_from_even <= 0.05:
            score = 82
            signals.append(
                {
                    "market_id": snapshot.market_id,
                    "snapshot_id": snapshot.id,
                    "kind": "knife_edge",
                    "severity": _severity(score),
                    "score": score,
                    "title": "Knife-edge probability",
                    "explanation": "YES is priced close to 50%, which can make new evidence unusually important.",
                }
            )
        elif distance_from_even <= 0.15:
            score = 58
            signals.append(
                {
                    "market_id": snapshot.market_id,
                    "snapshot_id": snapshot.id,
                    "kind": "uncertain_market",
                    "severity": _severity(score),
                    "score": score,
                    "title": "Uncertain market",
                    "explanation": "The market is not strongly resolved toward either side.",
                }
            )

    if spread is not None and spread >= 0.30:
        score = min(90, 55 + int(spread * 100))
        signals.append(
            {
                "market_id": snapshot.market_id,
                "snapshot_id": snapshot.id,
                "kind": "wide_spread",
                "severity": _severity(score),
                "score": score,
                "title": "Wide spread",
                "explanation": "Spread is wide, so paper-trading assumptions should be treated carefully.",
            }
        )

    if liquidity > 0 and liquidity < 50_000:
        score = 52
        signals.append(
            {
                "market_id": snapshot.market_id,
                "snapshot_id": snapshot.id,
                "kind": "low_liquidity",
                "severity": _severity(score),
                "score": score,
                "title": "Low-liquidity risk",
                "explanation": "Liquidity is low enough that simulated entries may not be realistic at scale.",
            }
        )

    return signals

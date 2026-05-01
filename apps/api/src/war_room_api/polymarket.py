import json
from datetime import datetime
from typing import Any

import httpx

from war_room_api.config import get_settings


def _as_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_jsonish_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if not isinstance(value, str) or not value:
        return []
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return []
    return parsed if isinstance(parsed, list) else []


def _parse_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(normalized).replace(tzinfo=None)
    except ValueError:
        return None


class PolymarketGammaClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.polymarket_gamma_base_url.rstrip("/")
        self.timeout = settings.request_timeout_seconds

    async def fetch_markets(self, limit: int = 100) -> list[dict[str, Any]]:
        params = {
            "active": "true",
            "closed": "false",
            "limit": limit,
            "order": "volume",
            "ascending": "false",
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/markets", params=params)
            response.raise_for_status()
            data = response.json()
        if not isinstance(data, list):
            raise ValueError("Unexpected Polymarket Gamma response shape")
        return data


def normalize_market(raw: dict[str, Any]) -> dict[str, Any]:
    market_id = str(raw.get("id") or raw.get("conditionId") or raw.get("slug"))
    outcome_prices = [_as_float(item) for item in _parse_jsonish_list(raw.get("outcomePrices"))]
    yes_price = outcome_prices[0] if len(outcome_prices) > 0 else _as_float(raw.get("lastTradePrice"))
    no_price = outcome_prices[1] if len(outcome_prices) > 1 else (
        round(1 - yes_price, 4) if yes_price is not None else None
    )
    spread = abs(yes_price - no_price) if yes_price is not None and no_price is not None else None

    return {
        "id": market_id,
        "question": str(raw.get("question") or raw.get("title") or "Untitled market"),
        "slug": raw.get("slug"),
        "condition_id": raw.get("conditionId"),
        "category": raw.get("category"),
        "active": bool(raw.get("active", True)),
        "closed": bool(raw.get("closed", False)),
        "end_date": _parse_datetime(raw.get("endDate") or raw.get("endDateIso")),
        "raw_json": json.dumps(raw, ensure_ascii=True, sort_keys=True),
        "snapshot": {
            "best_yes_price": yes_price,
            "best_no_price": no_price,
            "volume": _as_float(raw.get("volume") or raw.get("volumeNum")),
            "liquidity": _as_float(raw.get("liquidity") or raw.get("liquidityNum")),
            "spread": spread,
            "captured_at": _parse_datetime(raw.get("_capturedAt")),
        },
    }

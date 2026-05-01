from copy import deepcopy
from datetime import datetime, timedelta

from war_room_api.time import utc_now


SAMPLE_MARKETS = [
    {
        "id": "sample-fed-rate-cut-2026",
        "question": "Will the Fed cut interest rates before July 2026?",
        "slug": "will-the-fed-cut-interest-rates-before-july-2026",
        "conditionId": "0xsamplefed",
        "category": "Economics",
        "active": True,
        "closed": False,
        "endDate": "2026-07-01T00:00:00Z",
        "outcomePrices": "[\"0.62\", \"0.38\"]",
        "volume": "1578320.40",
        "liquidity": "241890.12",
    },
    {
        "id": "sample-ai-regulation-2026",
        "question": "Will the US pass major AI regulation in 2026?",
        "slug": "will-the-us-pass-major-ai-regulation-in-2026",
        "conditionId": "0xsampleai",
        "category": "Politics",
        "active": True,
        "closed": False,
        "endDate": "2026-12-31T00:00:00Z",
        "outcomePrices": "[\"0.31\", \"0.69\"]",
        "volume": "642991.88",
        "liquidity": "110293.55",
    },
    {
        "id": "sample-valorant-champions",
        "question": "Will an EMEA team win Valorant Champions 2026?",
        "slug": "will-an-emea-team-win-valorant-champions-2026",
        "conditionId": "0xsamplevalorant",
        "category": "Esports",
        "active": True,
        "closed": False,
        "endDate": "2026-10-15T00:00:00Z",
        "outcomePrices": "[\"0.47\", \"0.53\"]",
        "volume": "184920.01",
        "liquidity": "28994.10",
    },
]

SAMPLE_PRICE_SERIES = {
    "sample-fed-rate-cut-2026": [
        (0.54, 980_000, 190_000),
        (0.56, 1_060_000, 199_000),
        (0.55, 1_120_000, 205_000),
        (0.59, 1_240_000, 219_000),
        (0.61, 1_410_000, 230_000),
        (0.62, 1_578_320, 241_890),
    ],
    "sample-ai-regulation-2026": [
        (0.43, 240_000, 86_000),
        (0.39, 310_000, 91_000),
        (0.34, 470_000, 98_000),
        (0.36, 525_000, 103_000),
        (0.31, 642_992, 110_294),
    ],
    "sample-valorant-champions": [
        (0.38, 82_000, 18_000),
        (0.42, 104_000, 21_000),
        (0.49, 139_000, 24_500),
        (0.47, 184_920, 28_994),
    ],
}


def sample_market_history(limit: int) -> list[dict]:
    rows: list[dict] = []

    for market in SAMPLE_MARKETS[:limit]:
        series = SAMPLE_PRICE_SERIES.get(market["id"], [])
        captured_base = utc_now().replace(microsecond=0) - timedelta(
            minutes=20 * max(len(series) - 1, 0)
        )
        for index, (yes_price, volume, liquidity) in enumerate(series):
            raw = deepcopy(market)
            no_price = round(1 - yes_price, 4)
            raw["outcomePrices"] = f'["{yes_price:.4f}", "{no_price:.4f}"]'
            raw["volume"] = str(volume)
            raw["liquidity"] = str(liquidity)
            raw["_capturedAt"] = (captured_base + timedelta(minutes=20 * index)).isoformat()
            rows.append(raw)

    return rows

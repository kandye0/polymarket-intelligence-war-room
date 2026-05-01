import time
import asyncio

import httpx

from war_room_api.config import get_settings


async def check_external_sources() -> list[dict]:
    settings = get_settings()
    sources = [
        ("gamma", f"{settings.polymarket_gamma_base_url.rstrip('/')}/ok"),
        ("clob", f"{settings.polymarket_clob_base_url.rstrip('/')}/ok"),
        ("data_api", f"{settings.polymarket_data_base_url.rstrip('/')}/ok"),
    ]
    async with httpx.AsyncClient(timeout=5.0) as client:
        async def check_one(name: str, url: str) -> dict:
            started = time.perf_counter()
            try:
                response = await client.get(url)
                latency_ms = int((time.perf_counter() - started) * 1000)
                return {
                    "name": name,
                    "url": url,
                    "status": "ok" if response.is_success else "degraded",
                    "http_status": response.status_code,
                    "latency_ms": latency_ms,
                    "error_message": None,
                }
            except Exception as exc:
                latency_ms = int((time.perf_counter() - started) * 1000)
                error_message = str(exc) or exc.__class__.__name__
                return {
                    "name": name,
                    "url": url,
                    "status": "unavailable",
                    "http_status": None,
                    "latency_ms": latency_ms,
                    "error_message": error_message,
                }

        return await asyncio.gather(*(check_one(name, url) for name, url in sources))

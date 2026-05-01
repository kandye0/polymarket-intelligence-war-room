from unittest.mock import AsyncMock, patch

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from war_room_api.db import Base
from war_room_api.models import IngestionRun, Market
from war_room_api.services.ingestion import ingest_markets


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


async def failing_fetch_markets(limit: int):
    raise TimeoutError("live source unavailable")


def test_auto_source_records_failure_then_falls_back_to_sample(anyio_backend) -> None:
    session = make_session()

    with patch(
        "war_room_api.polymarket.PolymarketGammaClient.fetch_markets",
        new=AsyncMock(side_effect=failing_fetch_markets),
    ):
        import anyio

        run = anyio.run(ingest_markets, session, 3, False, "auto")

    runs = session.execute(select(IngestionRun).order_by(IngestionRun.id)).scalars().all()
    market_count = len(session.execute(select(Market)).scalars().all())

    assert run.status == "success"
    assert [item.status for item in runs] == ["failed", "success"]
    assert runs[0].source == "polymarket_gamma"
    assert runs[1].source == "sample_data"
    assert market_count == 3


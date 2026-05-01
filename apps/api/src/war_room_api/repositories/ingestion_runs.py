from sqlalchemy import Select, desc, select

from war_room_api.models import IngestionRun


def list_ingestion_runs_query(limit: int = 50) -> Select:
    return (
        select(IngestionRun)
        .order_by(desc(IngestionRun.started_at), desc(IngestionRun.id))
        .limit(limit)
    )


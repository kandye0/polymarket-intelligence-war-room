from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from war_room_api.db import get_session
from war_room_api.repositories.ingestion_runs import list_ingestion_runs_query
from war_room_api.schemas import IngestionRunOut

router = APIRouter(prefix="/ingestion-runs", tags=["ingestion-runs"])


@router.get("", response_model=list[IngestionRunOut])
def list_ingestion_runs(
    limit: int = Query(default=50, ge=1, le=250),
    session: Session = Depends(get_session),
) -> list[IngestionRunOut]:
    runs = session.execute(list_ingestion_runs_query(limit)).scalars().all()
    return [IngestionRunOut.model_validate(run) for run in runs]


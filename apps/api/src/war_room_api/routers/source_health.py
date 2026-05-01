from fastapi import APIRouter

from war_room_api.schemas import SourceHealthOut
from war_room_api.services.source_health import check_external_sources

router = APIRouter(prefix="/source-health", tags=["source-health"])


@router.get("", response_model=list[SourceHealthOut])
async def get_source_health() -> list[SourceHealthOut]:
    return [SourceHealthOut.model_validate(result) for result in await check_external_sources()]


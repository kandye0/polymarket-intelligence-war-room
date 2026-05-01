from fastapi import FastAPI

from war_room_api.config import get_settings
from war_room_api.db import init_db
from war_room_api.routers.agent_runs import router as agent_runs_router
from war_room_api.routers.briefs import router as briefs_router
from war_room_api.routers.ingestion_runs import router as ingestion_runs_router
from war_room_api.routers.markets import router as markets_router
from war_room_api.routers.paper import router as paper_router
from war_room_api.routers.signals import router as signals_router
from war_room_api.routers.source_health import router as source_health_router
from war_room_api.schemas import HealthResponse


def create_app() -> FastAPI:
    settings = get_settings()
    init_db()
    app = FastAPI(title=settings.app_name)

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok", app=settings.app_name)

    app.include_router(markets_router)
    app.include_router(signals_router)
    app.include_router(briefs_router)
    app.include_router(paper_router)
    app.include_router(agent_runs_router)
    app.include_router(ingestion_runs_router)
    app.include_router(source_health_router)
    return app


app = create_app()

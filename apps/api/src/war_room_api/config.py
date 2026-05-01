from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Polymarket Intelligence War Room"
    database_url: str = "sqlite:///./data/war_room.db"
    polymarket_gamma_base_url: str = "https://gamma-api.polymarket.com"
    polymarket_clob_base_url: str = "https://clob.polymarket.com"
    polymarket_data_base_url: str = "https://data-api.polymarket.com"
    request_timeout_seconds: float = 20.0

    model_config = SettingsConfigDict(env_prefix="WAR_ROOM_", env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()


def ensure_data_dir(database_url: str) -> None:
    if not database_url.startswith("sqlite:///"):
        return

    db_path = database_url.replace("sqlite:///", "", 1)
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

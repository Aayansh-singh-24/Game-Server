from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Setting(BaseSettings):
    """Settings loaded from environment variables or ``src/game_server/.env``."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    POSTGRES_DATABASE_URL: str
    MONGODB_DATABASE_URL: str


setting = Setting()

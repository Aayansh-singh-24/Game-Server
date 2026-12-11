from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Setting(BaseSettings):
    """Settings loaded from environment variables or ``src/game_server/.env``."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    POSTGRES_DATABASE_URL: str = Field(min_length=1)
    MONGODB_DATABASE_URL: str = Field(min_length=1)
    JWT_SECRET_KEY: SecretStr
    JWT_ALGORITHM: Literal["HS256"] = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, gt=0, le=1440)
    MATCHMAKING_WEBHOOK_TOKEN: SecretStr | None = None

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value().encode("utf-8")) < 32:
            raise ValueError("JWT_SECRET_KEY must contain at least 32 bytes")
        return value

    @field_validator("MATCHMAKING_WEBHOOK_TOKEN")
    @classmethod
    def validate_matchmaking_token(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None and len(value.get_secret_value().encode("utf-8")) < 32:
            raise ValueError("MATCHMAKING_WEBHOOK_TOKEN must contain at least 32 bytes")
        return value


setting = Setting()

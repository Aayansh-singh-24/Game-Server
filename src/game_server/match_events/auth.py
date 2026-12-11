"""Authentication for private service-to-service match handoff."""

import logging
import secrets

from fastapi import Header, HTTPException, status
from game_server.config.setting import setting

logger = logging.getLogger(__name__)


async def require_matchmaking_service(authorization: str | None = Header(default=None, alias="Authorization")) -> None:
    configured_token = setting.MATCHMAKING_WEBHOOK_TOKEN
    if configured_token is None:
        logger.error("Matchmaking handoff authentication is not configured")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,detail="Matchmaking handoff is not configured.")

    scheme, separator, supplied_token = (authorization or "").partition(" ")
    if (
        not separator
        or scheme.lower() != "bearer"
        or not secrets.compare_digest(
            supplied_token.strip(),
            configured_token.get_secret_value(),
        )
    ):
        logger.warning("Rejected match handoff request with invalid service credentials")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid service credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

"""HTTP-facing user operations that coordinate the user service."""

import logging

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from game_server.config.db import get_postgres_db
from game_server.user.models import User
from game_server.user.schemas import LoginRequest, RegistrationRequest
from game_server.user.services import userAccount

logger = logging.getLogger(__name__)


async def register(body: RegistrationRequest, db: AsyncSession) -> User:
    user = userAccount(db=db)
    try:
        return await user.register(body)
    except IntegrityError as exc:
        logger.info("User registration conflicted for username %s", body.username)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email is already registered.",
        ) from exc


async def login(body: LoginRequest, db: AsyncSession) -> dict:
    result = await userAccount(db=db).login(body)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return result


async def get_current_user(
    authorization: str | None = Header(default=None, alias="Authorization"),
    db: AsyncSession = Depends(get_postgres_db),
) -> User:
    current_user = await userAccount(db=db).get_current_user(authorization)
    if current_user is None:
        detail = "A bearer access token is required."
        scheme, _, token = (authorization or "").partition(" ")
        if scheme.lower() == "bearer" and token.strip():
            detail = "Invalid or expired access token."
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user

"""Registration and login business logic, following queue_service's controller pattern."""

import logging

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from game_server.config.db import get_postgres_db
from game_server.user.models import User
from game_server.user.schemas import LoginRequest, RegistrationRequest
from game_server.user.security import create_access_token, get_user_id_from_token, hash_password, verify_password

logger = logging.getLogger(__name__)


async def register(body: RegistrationRequest, db: AsyncSession) -> User:
    user = User(
        name=body.name,
        username=body.username,
        email=body.email,
        hashed_password=hash_password(body.password),
        gender=body.gender,
        age=body.age,
    )
    db.add(user)
    try:
        await db.commit()
        await db.refresh(user)
    except IntegrityError as exc:
        await db.rollback()
        logger.info("User registration conflicted for username %s", body.username)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username or email is already registered.") from exc
    except Exception:
        await db.rollback()
        logger.exception("Failed to register user %s", body.username)
        raise
    logger.info("Registered user %s", user.username)
    return user


async def login(body: LoginRequest, db: AsyncSession) -> dict:
    result = await db.execute(select(User).where(User.username == body.username))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {"access_token": create_access_token(user.id), "token_type": "bearer", "user": user}


async def get_current_user(
    authorization: str | None = Header(default=None, alias="Authorization"),
    db: AsyncSession = Depends(get_postgres_db),
) -> User:
    
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A bearer access token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = get_user_id_from_token(token.strip())
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

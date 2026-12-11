"""Database-backed user operations used by the user controller."""

import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from game_server.user.models import User
from game_server.user.schemas import LoginRequest, RegistrationRequest
from game_server.user.security import (
    create_access_token,
    get_user_id_from_token,
    hash_password,
    verify_password,
    verify_unknown_user_password,
)

logger = logging.getLogger(__name__)


class userAccount:
    """Encapsulates user database operations for one request session."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, body: RegistrationRequest) -> User:
        user = User(
            name=body.name,
            username=body.username,
            email=body.email,
            hashed_password=hash_password(body.password),
            gender=body.gender,
            age=body.age,
        )
        try:
            self.db.add(user)
            await self.db.commit()
            await self.db.refresh(user)
        except IntegrityError:
            await self.db.rollback()
            raise
        except Exception:
            await self.db.rollback()
            logger.exception("Failed to register user %s", body.username)
            raise

        logger.info("Registered user %s", user.username)
        return user

    async def login(self, body: LoginRequest) -> dict | None:
        result = await self.db.execute(select(User).where(User.username == body.username))
        user = result.scalar_one_or_none()
        if user is None:
            verify_unknown_user_password(body.password)
            return None
        if not verify_password(body.password, user.hashed_password):
            return None

        return {"access_token": create_access_token(user.id), "token_type": "bearer", "user": user}

    async def get_current_user(self, authorization: str | None) -> User | None:
        scheme, _, token = (authorization or "").partition(" ")
        if scheme.lower() != "bearer" or not token.strip():
            return None

        user_id = get_user_id_from_token(token.strip())
        if user_id is None:
            return None

        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

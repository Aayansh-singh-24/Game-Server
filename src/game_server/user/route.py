"""HTTP routes that delegate authentication work to the controller."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from game_server.config.db import get_postgres_db
from game_server.user import controller
from game_server.user.models import User
from game_server.user.schemas import LoginRequest, RegistrationRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(body: RegistrationRequest, db: AsyncSession = Depends(get_postgres_db)) -> User:
    return await controller.register(body, db)


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_postgres_db)) -> dict:
    return await controller.login(body, db)



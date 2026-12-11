"""Database model for one game session per matchmaking match."""

from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from game_server.config.db import Base


class GameSession(Base):
    __tablename__ = "game_sessions"

    # The matchmaking match ID is also the idempotency key.
    match_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    players: Mapped[list[dict[str, str]]] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="received")
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

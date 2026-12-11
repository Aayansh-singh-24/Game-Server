"""Create game-session records idempotently from accepted match assignments."""

import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from game_server.match_events.schemas import MatchAssignmentEvent
from game_server.sessions.models import GameSession

logger = logging.getLogger(__name__)


class GameSessionService:
    """Persists one session record for each match ID."""

    class Conflict(Exception):
        """Raised when a match ID is reused with different participants."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def _find_by_match_id(self, match_id: str) -> GameSession | None:
        result = await self.db.execute(
            select(GameSession).where(GameSession.match_id == match_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    def _players_payload(event: MatchAssignmentEvent) -> list[dict[str, str]]:
        return [{"playerId": player.player_id} for player in event.players]

    async def accept_match_assignment(self, event: MatchAssignmentEvent) -> bool:
        """Save the session; return True only when this is an identical retry."""
        match_id = str(event.match_id)
        players = self._players_payload(event)

        existing = await self._find_by_match_id(match_id)
        if existing is not None:
            if existing.players != players:
                logger.warning(
                    "Match %s was retried with different participants", match_id
                )
                raise self.Conflict(
                    "This matchId was already received with different participants."
                )
            return True

        self.db.add(
            GameSession(
                match_id=match_id,
                players=players,
                status="received",
            )
        )
        try:
            await self.db.commit()
            logger.info("Created game session record for match %s", match_id)
            return False
        except IntegrityError:
            # Another request may have inserted this match after our initial lookup.
            await self.db.rollback()
            existing = await self._find_by_match_id(match_id)
            if existing is not None and existing.players == players:
                logger.info("Concurrent retry confirmed for match %s", match_id)
                return True
            if existing is not None:
                raise self.Conflict(
                    "This matchId was already received with different participants."
                )
            raise

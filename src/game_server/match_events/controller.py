"""HTTP-facing match assignment operations that coordinate the match service."""

import logging

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from game_server.match_events.schemas import MatchAssignmentEvent, MatchEventAccepted
from game_server.sessions.service import GameSessionService

logger = logging.getLogger(__name__)


async def receive_match_assignment(body: MatchAssignmentEvent,db: AsyncSession) -> MatchEventAccepted:
    """Persist an assignment and translate service errors into HTTP responses."""
    try:
        duplicate = await GameSessionService(db).accept_match_assignment(body)
    except GameSessionService.Conflict as exc:
        logger.warning("Conflicting assignment received for match %s", body.match_id)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(exc)) from exc
    except IntegrityError as exc:
        logger.exception("Could not persist match assignment %s", body.match_id)
        raise HTTPException( status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Could not persist match assignment.") from exc

    logger.info("Accepted match assignment %s%s",body.match_id," as an identical retry" if duplicate else "")
    return MatchEventAccepted(match_id=body.match_id, duplicate=duplicate)

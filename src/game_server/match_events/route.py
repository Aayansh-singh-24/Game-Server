"""Private endpoint for receiving committed match assignments."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from game_server.config.db import get_postgres_db
from game_server.match_events.auth import require_matchmaking_service
from game_server.match_events import controller
from game_server.match_events.schemas import MatchAssignmentEvent, MatchEventAccepted

router = APIRouter(tags=["internal match handoff"])

@router.post("/internal/v1/matches",
    response_model=MatchEventAccepted,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(require_matchmaking_service)],
)
async def receive_match_assignment(body: MatchAssignmentEvent,db: AsyncSession = Depends(get_postgres_db)) -> MatchEventAccepted:
    """Durably accept an assignment; arena allocation is handled by the session layer."""
    return await controller.receive_match_assignment(body, db)

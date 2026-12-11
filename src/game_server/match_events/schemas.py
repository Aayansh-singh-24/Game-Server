"""Request and response contracts for match assignment handoff."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class MatchParticipant(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    player_id: str = Field(alias="playerId", min_length=1, max_length=128)

    @model_validator(mode="after")
    def player_id_must_not_be_blank(self):
        normalized = self.player_id.strip()
        if not normalized:
            raise ValueError("playerId cannot be blank")
        if any(ord(character) < 32 or ord(character) == 127 for character in normalized):
            raise ValueError("playerId cannot contain control characters")
        self.player_id = normalized
        return self


class MatchAssignmentEvent(BaseModel):
    """Matchmaking's committed assignment for exactly two authenticated players."""

    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    match_id: UUID = Field(alias="matchId")
    players: list[MatchParticipant] = Field(min_length=2, max_length=2)

    @model_validator(mode="after")
    def players_must_be_distinct(self):
        player_ids = [player.player_id for player in self.players]
        if len(set(player_ids)) != 2:
            raise ValueError("A match must contain two distinct players")
        return self


# Respose class 
class MatchEventAccepted(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    match_id: UUID = Field(alias="matchId")
    status: str = "accepted"
    duplicate: bool = False

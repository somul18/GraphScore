"""Domain models for GraphScore."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TypedDict


class GameInput(TypedDict):
    """Input shape for bulk loading games."""

    played_at: datetime
    team_a: str
    team_b: str
    team_a_score: int
    team_b_score: int


class GraphReport(TypedDict):
    """Serializable report data for the graph."""

    nodes: list[dict[str, str | int | None]]
    edges: list[dict[str, str | int]]


@dataclass(frozen=True, slots=True)
class Team:
    """A sports team tracked by GraphScore."""

    name: str
    sport: str
    division: str
    standing: int | None = None

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("team name cannot be empty")
        if not self.sport.strip():
            raise ValueError("sport cannot be empty")
        if not self.division.strip():
            raise ValueError("division cannot be empty")
        if self.standing is not None and self.standing < 1:
            raise ValueError("standing must be a positive integer")


@dataclass(frozen=True, slots=True)
class Score:
    """Score for team A and team B in one game."""

    team_a: int
    team_b: int

    def __post_init__(self) -> None:
        if self.team_a < 0 or self.team_b < 0:
            raise ValueError("scores cannot be negative")


@dataclass(frozen=True, slots=True)
class GameResult:
    """One ingested game result."""

    played_at: datetime
    score: Score
    team_a: Team
    team_b: Team

    def __post_init__(self) -> None:
        if self.team_a.name == self.team_b.name:
            raise ValueError("a game requires two different teams")

    @property
    def is_tie(self) -> bool:
        return self.score.team_a == self.score.team_b

    @property
    def winner(self) -> Team | None:
        if self.is_tie:
            return None
        if self.score.team_a > self.score.team_b:
            return self.team_a
        return self.team_b

    @property
    def loser(self) -> Team | None:
        if self.is_tie:
            return None
        if self.score.team_a < self.score.team_b:
            return self.team_a
        return self.team_b

    def matrix_tuple(self) -> tuple[datetime, int, int]:
        return (self.played_at, self.score.team_a, self.score.team_b)

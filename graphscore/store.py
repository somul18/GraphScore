"""Storage and reporting services for GraphScore."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Iterable

from graphscore.graph import (
    build_graph_report,
    build_pygraph,
    write_dot_visualization,
    write_html_visualization,
)
from graphscore.models import GameInput, GameResult, GraphReport, Score, Team

MatrixValue = tuple[datetime, int, int]
ScoreMatrix = dict[str, dict[str, list[MatrixValue]]]


class GraphScore:
    """Stores teams and game results in a team-by-team matrix."""

    def __init__(self) -> None:
        self._teams: dict[str, Team] = {}
        self._games: list[GameResult] = []
        self._matrix: dict[str, dict[str, list[MatrixValue]]] = defaultdict(
            lambda: defaultdict(list)
        )

    @property
    def teams(self) -> tuple[Team, ...]:
        return tuple(self._teams.values())

    @property
    def games(self) -> tuple[GameResult, ...]:
        return tuple(self._games)

    def add_team(self, team: Team) -> None:
        existing = self._teams.get(team.name)
        if existing is not None and existing != team:
            raise ValueError(f"team already exists with different data: {team.name}")

        self._teams[team.name] = team
        self._ensure_team_in_matrix(team.name)

    def record_game(
        self,
        played_at: datetime,
        score: Score,
        team_a: Team,
        team_b: Team,
    ) -> GameResult:
        self.add_team(team_a)
        self.add_team(team_b)

        game = GameResult(
            played_at=played_at,
            score=score,
            team_a=self._teams[team_a.name],
            team_b=self._teams[team_b.name],
        )
        self._games.append(game)

        self._matrix[team_a.name][team_b.name].append(game.matrix_tuple())
        self._matrix[team_b.name][team_a.name].append(game.matrix_tuple())
        return game

    def matrix(self) -> ScoreMatrix:
        """Return a copy of the full team-by-team score matrix."""

        return {
            row: {column: list(values) for column, values in columns.items()}
            for row, columns in self._matrix.items()
        }

    def games_between(self, team_a_name: str, team_b_name: str) -> list[MatrixValue]:
        return list(self._matrix[team_a_name][team_b_name])

    def load_matrix(
        self,
        teams: Iterable[Team],
        games: Iterable[GameInput],
    ) -> ScoreMatrix:
        """Bulk load teams and game tuples into the score matrix.

        The game input shape is:
        {
            "played_at": datetime(...),
            "team_a": "Team name",
            "team_b": "Team name",
            "team_a_score": 100,
            "team_b_score": 97,
        }
        """

        for team in teams:
            self.add_team(team)

        for game in games:
            team_a = self._team_by_name(game["team_a"])
            team_b = self._team_by_name(game["team_b"])
            self.record_game(
                game["played_at"],
                Score(game["team_a_score"], game["team_b_score"]),
                team_a,
                team_b,
            )

        return self.matrix()

    def win_counts(self) -> dict[tuple[str, str], int]:
        """Return directed win counts keyed by `(winner_name, loser_name)`."""

        counts: dict[tuple[str, str], int] = defaultdict(int)
        for game in self._games:
            winner = game.winner
            loser = game.loser
            if winner is None or loser is None:
                continue
            counts[(winner.name, loser.name)] += 1
        return dict(counts)

    def to_pygraph(self):
        return build_pygraph(self.teams, self.win_counts())

    def graph_report(self) -> GraphReport:
        return build_graph_report(self.teams, self.win_counts())

    def write_graph_visualization(self, output_path: str | Path) -> Path:
        return write_dot_visualization(self.teams, self.win_counts(), output_path)

    def write_html_visualization(self, output_path: str | Path) -> Path:
        return write_html_visualization(self.teams, self.win_counts(), output_path)

    @classmethod
    def from_games(cls, games: Iterable[GameResult]) -> "GraphScore":
        store = cls()
        for game in games:
            store.record_game(game.played_at, game.score, game.team_a, game.team_b)
        return store

    def _ensure_team_in_matrix(self, team_name: str) -> None:
        for existing_name in self._teams:
            self._matrix[team_name][existing_name]
            self._matrix[existing_name][team_name]

    def _team_by_name(self, name: str) -> Team:
        try:
            return self._teams[name]
        except KeyError as exc:
            raise ValueError(f"unknown team in game input: {name}") from exc

"""Reusable test data for GraphScore."""

from __future__ import annotations

from datetime import datetime

from graphscore.models import GameInput, Team

TEST_TEAMS: tuple[Team, ...] = (
    Team("New York Yankees", "baseball", "American League East", 2),
    Team("Boston Red Sox", "baseball", "American League East", 4),
    Team("Baltimore Orioles", "baseball", "American League East", 1),
    Team("Cleveland Guardians", "baseball", "American League Central", 1),
    Team("Minnesota Twins", "baseball", "American League Central", 3),
    Team("Los Angeles Lakers", "basketball", "Pacific", 3),
    Team("Golden State Warriors", "basketball", "Pacific", 2),
    Team("Phoenix Suns", "basketball", "Pacific", 4),
    Team("Boston Celtics", "basketball", "Atlantic", 1),
    Team("New York Knicks", "basketball", "Atlantic", 2),
)

TEST_GAMES: tuple[GameInput, ...] = (
    {
        "played_at": datetime(2026, 4, 1, 19, 5),
        "team_a": "New York Yankees",
        "team_b": "Boston Red Sox",
        "team_a_score": 5,
        "team_b_score": 3,
    },
    {
        "played_at": datetime(2026, 4, 2, 19, 5),
        "team_a": "Baltimore Orioles",
        "team_b": "New York Yankees",
        "team_a_score": 4,
        "team_b_score": 2,
    },
    {
        "played_at": datetime(2026, 4, 3, 13, 10),
        "team_a": "Cleveland Guardians",
        "team_b": "Minnesota Twins",
        "team_a_score": 6,
        "team_b_score": 1,
    },
    {
        "played_at": datetime(2026, 4, 4, 18, 40),
        "team_a": "Minnesota Twins",
        "team_b": "Baltimore Orioles",
        "team_a_score": 3,
        "team_b_score": 7,
    },
    {
        "played_at": datetime(2026, 4, 5, 19, 30),
        "team_a": "Los Angeles Lakers",
        "team_b": "Golden State Warriors",
        "team_a_score": 112,
        "team_b_score": 108,
    },
    {
        "played_at": datetime(2026, 4, 6, 20, 0),
        "team_a": "Phoenix Suns",
        "team_b": "Los Angeles Lakers",
        "team_a_score": 101,
        "team_b_score": 117,
    },
    {
        "played_at": datetime(2026, 4, 7, 19, 30),
        "team_a": "Boston Celtics",
        "team_b": "New York Knicks",
        "team_a_score": 121,
        "team_b_score": 116,
    },
    {
        "played_at": datetime(2026, 4, 8, 19, 0),
        "team_a": "Golden State Warriors",
        "team_b": "Phoenix Suns",
        "team_a_score": 99,
        "team_b_score": 104,
    },
    {
        "played_at": datetime(2026, 4, 9, 19, 30),
        "team_a": "New York Knicks",
        "team_b": "Los Angeles Lakers",
        "team_a_score": 110,
        "team_b_score": 106,
    },
    {
        "played_at": datetime(2026, 4, 10, 20, 0),
        "team_a": "Boston Celtics",
        "team_b": "Golden State Warriors",
        "team_a_score": 114,
        "team_b_score": 118,
    },
    {
        "played_at": datetime(2026, 4, 11, 16, 5),
        "team_a": "Boston Red Sox",
        "team_b": "Cleveland Guardians",
        "team_a_score": 8,
        "team_b_score": 5,
    },
    {
        "played_at": datetime(2026, 4, 12, 13, 35),
        "team_a": "New York Yankees",
        "team_b": "Minnesota Twins",
        "team_a_score": 2,
        "team_b_score": 2,
    },
)

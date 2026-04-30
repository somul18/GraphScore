from __future__ import annotations

import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from graphscore import GraphScore, Score, Team
from graphscore.test_data import TEST_GAMES, TEST_TEAMS


class GraphScoreTests(unittest.TestCase):
    def test_records_games_in_symmetric_team_matrix(self) -> None:
        lakers = Team("Los Angeles Lakers", "basketball", "Pacific", 3)
        warriors = Team("Golden State Warriors", "basketball", "Pacific", 2)

        system = GraphScore()
        system.record_game(datetime(2026, 1, 10, 19, 30), Score(112, 108), lakers, warriors)

        expected = [(datetime(2026, 1, 10, 19, 30), 112, 108)]
        self.assertEqual(system.games_between("Los Angeles Lakers", "Golden State Warriors"), expected)
        self.assertEqual(system.games_between("Golden State Warriors", "Los Angeles Lakers"), expected)

    def test_win_counts_are_directed_from_winner_to_loser(self) -> None:
        team_a = Team("Team A", "baseball", "East", 1)
        team_b = Team("Team B", "baseball", "East", 2)

        system = GraphScore()
        system.record_game(datetime(2026, 4, 1, 18, 0), Score(6, 4), team_a, team_b)
        system.record_game(datetime(2026, 4, 2, 18, 0), Score(3, 8), team_a, team_b)
        system.record_game(datetime(2026, 4, 3, 18, 0), Score(5, 5), team_a, team_b)

        self.assertEqual(system.win_counts(), {("Team A", "Team B"): 1, ("Team B", "Team A"): 1})

    def test_rejects_same_named_teams_with_different_metadata(self) -> None:
        system = GraphScore()
        system.add_team(Team("Mets", "baseball", "National League East", 1))

        with self.assertRaises(ValueError):
            system.add_team(Team("Mets", "baseball", "National League West", 1))

    def test_load_matrix_loads_test_data(self) -> None:
        system = GraphScore()

        matrix = system.load_matrix(TEST_TEAMS, TEST_GAMES)

        self.assertEqual(len(system.teams), 10)
        self.assertEqual(len(system.games), 12)
        self.assertEqual(
            matrix["New York Yankees"]["Boston Red Sox"],
            [(datetime(2026, 4, 1, 19, 5), 5, 3)],
        )

    def test_graph_report_contains_nodes_and_directed_edges(self) -> None:
        system = GraphScore()
        system.load_matrix(TEST_TEAMS, TEST_GAMES)

        report = system.graph_report()

        self.assertEqual(len(report["nodes"]), 10)
        self.assertIn(
            {"source": "New York Yankees", "target": "Boston Red Sox", "wins": 1},
            report["edges"],
        )

    def test_write_graph_visualization_writes_dot_file(self) -> None:
        system = GraphScore()
        system.load_matrix(TEST_TEAMS, TEST_GAMES)

        with TemporaryDirectory() as temp_dir:
            path = system.write_graph_visualization(Path(temp_dir) / "report.dot")
            contents = path.read_text(encoding="utf-8")

        self.assertIn("digraph GraphScore", contents)
        self.assertIn('"New York Yankees" -> "Boston Red Sox"', contents)

    def test_write_html_visualization_writes_svg_report(self) -> None:
        system = GraphScore()
        system.load_matrix(TEST_TEAMS, TEST_GAMES)

        with TemporaryDirectory() as temp_dir:
            path = system.write_html_visualization(Path(temp_dir) / "report.html")
            contents = path.read_text(encoding="utf-8")

        self.assertIn("<svg", contents)
        self.assertIn("GraphScore Report", contents)


if __name__ == "__main__":
    unittest.main()

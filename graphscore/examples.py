"""Example usage for GraphScore."""

from __future__ import annotations

from datetime import datetime

from graphscore import GraphDependencyError, GraphScore, Score, Team


def main() -> None:
    yankees = Team("New York Yankees", "baseball", "American League East", 2)
    red_sox = Team("Boston Red Sox", "baseball", "American League East", 4)
    orioles = Team("Baltimore Orioles", "baseball", "American League East", 1)

    system = GraphScore()
    system.record_game(datetime(2026, 4, 28, 19, 5), Score(5, 3), yankees, red_sox)
    system.record_game(datetime(2026, 4, 29, 19, 5), Score(2, 7), yankees, orioles)
    system.record_game(datetime(2026, 4, 30, 13, 5), Score(4, 1), red_sox, orioles)

    print("Matrix")
    for row, columns in system.matrix().items():
        print(row, columns)

    print("\nWin counts")
    print(system.win_counts())

    try:
        graph = system.to_pygraph()
    except GraphDependencyError as exc:
        print(f"\nGraph not generated: {exc}")
    else:
        print("\nGraph nodes")
        print(graph.nodes())
        print("\nGraph edges")
        print(graph.edges())


if __name__ == "__main__":
    main()

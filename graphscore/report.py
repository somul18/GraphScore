"""Command-line report generation for GraphScore test data."""

from __future__ import annotations

from pathlib import Path

from graphscore.store import GraphScore
from graphscore.test_data import TEST_GAMES, TEST_TEAMS


def main() -> None:
    system = GraphScore()
    system.load_matrix(TEST_TEAMS, TEST_GAMES)

    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)
    dot_path = system.write_graph_visualization(output_dir / "graphscore_report.dot")
    html_path = system.write_html_visualization(output_dir / "graphscore_report.html")

    print("Loaded teams:", len(system.teams))
    print("Loaded games:", len(system.games))
    print("Directed win edges:", len(system.win_counts()))
    print("Graph report:")
    print(system.graph_report())
    print(f"DOT visualization written to: {dot_path}")
    print(f"HTML visualization written to: {html_path}")
    print("Render PNG with: dot -Tpng reports/graphscore_report.dot -o reports/graphscore_report.png")


if __name__ == "__main__":
    main()

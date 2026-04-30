"""Graph export helpers."""

from __future__ import annotations

from collections import defaultdict
from html import escape
from pathlib import Path
from typing import Mapping

from graphscore.models import Team


class GraphDependencyError(RuntimeError):
    """Raised when graph export is requested without the graph package."""


def build_pygraph(teams: tuple[Team, ...], win_counts: Mapping[tuple[str, str], int]):
    """Build a directed PyGraph graph for teams and wins."""

    try:
        from pygraph.classes.digraph import digraph
    except ImportError as exc:
        raise GraphDependencyError(
            "Graph export requires PyGraph. Install it with "
            "`python3 -m pip install python-graph-core`."
        ) from exc

    graph = digraph()

    for team in teams:
        graph.add_node(
            team.name,
            attrs=[
                ("sport", team.sport),
                ("division", team.division),
                ("standing", "" if team.standing is None else str(team.standing)),
            ],
        )

    for (winner, loser), wins in win_counts.items():
        graph.add_edge(
            (winner, loser),
            wt=wins,
            label=str(wins),
            attrs=[("wins", str(wins))],
        )

    return graph


def build_graph_report(
    teams: tuple[Team, ...],
    win_counts: Mapping[tuple[str, str], int],
) -> dict[str, list[dict[str, str | int | None]]]:
    """Build a plain-Python report of nodes and directed win edges."""

    nodes = [
        {
            "id": team.name,
            "sport": team.sport,
            "division": team.division,
            "standing": team.standing,
        }
        for team in teams
    ]
    edges = [
        {"source": winner, "target": loser, "wins": wins}
        for (winner, loser), wins in sorted(win_counts.items())
    ]
    return {"nodes": nodes, "edges": edges}


def write_dot_visualization(
    teams: tuple[Team, ...],
    win_counts: Mapping[tuple[str, str], int],
    output_path: str | Path,
) -> Path:
    """Write a Graphviz DOT visualization for the graph report."""

    path = Path(output_path)
    lines = [
        "digraph GraphScore {",
        '  graph [label="GraphScore", labelloc="t", rankdir="LR"];',
        '  node [shape=box, style="rounded,filled", fillcolor="#f8fafc", color="#334155"];',
        '  edge [color="#2563eb", fontcolor="#1e3a8a"];',
    ]

    for team in teams:
        standing = "N/A" if team.standing is None else str(team.standing)
        label = f"{team.name}\\n{team.division}\\nStanding: {standing}"
        lines.append(
            f'  "{_dot_escape(team.name)}" '
            f'[label="{_dot_escape(label)}", tooltip="{_dot_escape(team.sport)}"];'
        )

    for (winner, loser), wins in sorted(win_counts.items()):
        lines.append(
            f'  "{_dot_escape(winner)}" -> "{_dot_escape(loser)}" '
            f'[label="{wins}", weight="{wins}", wins="{wins}"];'
        )

    lines.append("}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_html_visualization(
    teams: tuple[Team, ...],
    win_counts: Mapping[tuple[str, str], int],
    output_path: str | Path,
) -> Path:
    """Write a dependency-free HTML/SVG graph visualization."""

    path = Path(output_path)
    positions = _layout_positions(teams)
    width = 1180
    height = max(520, max((y for _, y in positions.values()), default=420) + 90)

    edges = []
    for (winner, loser), wins in sorted(win_counts.items()):
        x1, y1 = positions[winner]
        x2, y2 = positions[loser]
        edges.append(
            f'<line x1="{x1 + 130}" y1="{y1}" x2="{x2 - 130}" y2="{y2}" '
            'stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)" />'
        )
        edges.append(
            f'<text x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 - 8}" '
            'class="edge-label">'
            f'{wins}</text>'
        )

    nodes = []
    for team in teams:
        x, y = positions[team.name]
        standing = "N/A" if team.standing is None else str(team.standing)
        nodes.append(
            f'<g class="node" transform="translate({x - 130}, {y - 36})">'
            '<rect width="260" height="72" rx="8" />'
            f'<text x="14" y="24" class="name">{escape(team.name)}</text>'
            f'<text x="14" y="45">{escape(team.division)}</text>'
            f'<text x="14" y="62">Standing: {escape(standing)} | {escape(team.sport)}</text>'
            '</g>'
        )

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>GraphScore Report</title>
  <style>
    body {{
      margin: 0;
      font-family: Arial, sans-serif;
      color: #0f172a;
      background: #f8fafc;
    }}
    main {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 28px;
    }}
    h1 {{
      margin: 0 0 6px;
      font-size: 28px;
    }}
    p {{
      margin: 0 0 20px;
      color: #475569;
    }}
    svg {{
      width: 100%;
      height: auto;
      background: #ffffff;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
    }}
    .node rect {{
      fill: #f8fafc;
      stroke: #334155;
      stroke-width: 1.4;
    }}
    .node text {{
      fill: #334155;
      font-size: 12px;
    }}
    .node .name {{
      fill: #0f172a;
      font-size: 14px;
      font-weight: 700;
    }}
    .edge-label {{
      fill: #1e3a8a;
      font-size: 13px;
      font-weight: 700;
      paint-order: stroke;
      stroke: white;
      stroke-width: 4px;
    }}
  </style>
</head>
<body>
  <main>
    <h1>GraphScore Report</h1>
    <p>Nodes are teams. Directed edges point from winner to loser. Edge labels are win counts.</p>
    <svg viewBox="0 0 {width} {height}" role="img" aria-label="GraphScore directed wins graph">
      <defs>
        <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3"
          orient="auto" markerUnits="strokeWidth">
          <path d="M0,0 L0,6 L9,3 z" fill="#2563eb" />
        </marker>
      </defs>
      {''.join(edges)}
      {''.join(nodes)}
    </svg>
  </main>
</body>
</html>
"""
    path.write_text(html, encoding="utf-8")
    return path


def _dot_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _layout_positions(teams: tuple[Team, ...]) -> dict[str, tuple[int, int]]:
    divisions: dict[str, list[Team]] = defaultdict(list)
    for team in teams:
        divisions[f"{team.sport}: {team.division}"].append(team)

    positions: dict[str, tuple[int, int]] = {}
    groups = sorted(divisions.items())
    left_x = 180
    right_x = 1000
    y = 90

    for group_index, (_, group_teams) in enumerate(groups):
        x = left_x if group_index % 2 == 0 else right_x
        for team in sorted(group_teams, key=lambda item: (item.standing or 999, item.name)):
            positions[team.name] = (x, y)
            y += 86
        y += 28

    return positions

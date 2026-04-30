# GraphScore

GraphScore stores sports game results in a team-by-team score matrix and exports
the results as a directed graph.

## Model

- Teams have a name, sport, division, and optional division standing.
- Games are ingested as `(date_time, score, team_a, team_b)`.
- The matrix uses teams as both rows and columns.
- Each cell contains the list of games played between the row team and column
  team, stored as `(date_time, team_a_score, team_b_score)`.
- The graph has teams as nodes.
- Node attributes include `sport`, `division`, and `standing`.
- Directed edges point from winner to loser.
- Edge attribute `wins` is the number of times the source team beat the target.

## Quick Start

```bash
python3 -m graphscore.examples
```

## Load Test Data Into The Matrix

```python
from graphscore import GraphScore
from graphscore.test_data import TEST_GAMES, TEST_TEAMS

system = GraphScore()
matrix = system.load_matrix(TEST_TEAMS, TEST_GAMES)

print(matrix["New York Yankees"]["Boston Red Sox"])
print(system.win_counts())
```

## Generate The Graph Report

```python
report = system.graph_report()
print(report["nodes"])
print(report["edges"])
```

## Generate A Visualization

Write a Graphviz DOT file:

```python
system.write_graph_visualization("reports/graphscore_report.dot")
```

Write a dependency-free HTML/SVG report:

```python
system.write_html_visualization("reports/graphscore_report.html")
```

Render it to PNG if Graphviz is installed on your machine:

```bash
dot -Tpng reports/graphscore_report.dot -o reports/graphscore_report.png
```

Or run the included report command:

```bash
python3 -m graphscore.report
```

## Optional Graph Dependency

Graph export uses PyGraph from `python-graph-core`:

```bash
python3 -m pip install python-graph-core
```

The core matrix storage works without PyGraph.

## Run Tests

```bash
python3 -m unittest
```

# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/z1ef/maze-shortest-path-fast/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/z1ef/maze-shortest-path-fast/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

`main.py` reads grid mazes from `/input/<id>.in` (via `MAKEFUN_INPUT_DIR`
when set) and writes, for each maze, the number of moves in a shortest
path from `S` to `E` — or `-1` when `E` cannot be reached — to
`/output/<id>.out`, one answer per line.

## Approach

Single-shot `os.read` of the whole input, offset-based maze splitting
(no per-maze copies), and a wall-padded `bytearray` grid built with one
`bytes.translate`, so neighbour indices need no bounds checks. Each
maze is routed to the cheapest exact solver for its shape:

- **Trivial shapes** — adjacent `S`/`E`, a single row or column, no
  walls (Manhattan distance), `S` or `E` fully enclosed, a full wall
  row or column strictly between them, or an open monotone L route
  (which proves the Manhattan distance optimal).
- **Corridor-dense mazes** (≥48.5% walls: perfect mazes, serpentines,
  dense walls) — plain BFS with a list queue drained by head index.
- **Everything else** — a capped heuristic DFS probe first: it returns
  the Manhattan distance at once when its path is optimal, proves
  unreachability when it exhausts the start component, and otherwise
  estimates the path length to choose between:
  - **bidirectional bitset BFS** over one big int (one guard bit per
    row, sides expanding a level at a time) — fastest on open,
    sparse, pillar and room grids; and
  - **bidirectional cell BFS** with parity level marks (no distance
    array; the first meeting level gives the exact answer) — fastest
    on winding mazes where bitset levels would not pay.
- A probe that snakes to full depth without reaching `E` (corridor or
  barrier) routes straight to plain BFS.

Output goes out in one `os.write` over a `memoryview`, then
`os._exit(0)` skips interpreter shutdown. Python 3.13, standard
library only, single file.

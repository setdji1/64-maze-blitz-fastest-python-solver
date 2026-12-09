# 64-Maze Blitz: Fastest Python Solver

Fast exact shortest-path solver for batches of grid mazes (make.fun bounty).

`main.py` reads the batch from `/input/<id>.in` and writes one shortest-path
length per maze to `/output/<id>.out` (4-directional moves, `-1` when
unreachable). It uses a flat padded grid and a bidirectional BFS over a
single sign-encoded distance array, expanding the smaller frontier.

Revision (9 Dec 2026): the solver is split into parse / solve / output
stages, mazes missing `S` or `E` answer `-1` instead of erroring, and
empty input yields no answers; behaviour and speed are unchanged.

Run locally against the sample (stdin/stdout fallback):

```sh
python3 main.py < sample.txt
```

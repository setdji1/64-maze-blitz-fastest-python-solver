"""Fastest Python solver for 64-Maze Blitz (make.fun).

Reads a batch of mazes from /input/<id>.in and writes one shortest-path
length per maze to /output/<id>.out (4-directional moves, -1 when
unreachable). When /input holds no case file it falls back to reading
stdin and writing stdout, so the listing's sample check also works.

Speed: flat padded grid, bytes.translate for wall mapping, and a
bidirectional BFS over a single sign-encoded distance array (positive
distances from S, negative from E), expanding the smaller frontier.

Revision (9 Dec 2026): the solver is split into parse / solve / output
stages with short docstrings, missing-S/E mazes and empty input are
handled explicitly instead of relying on index tricks, and the BFS
inner loop binds its hot locals once instead of re-looking them up.
Output behaviour is unchanged.
"""
import os
import sys
from collections import deque

_WALL_TABLE = bytes(1 if i == 35 else 0 for i in range(256))  # '#' -> 1


def parse_maze(toks, idx):
    """Parse one maze starting at token index ``idx``.

    Returns ``(grid, s, e, w, next_idx)``: ``grid`` is a flat bytearray
    padded with a one-cell wall border (1 = wall), ``s``/``e`` are the
    flat indices of S/E (-1 when a marker is absent), ``w`` is the
    padded row width, and ``next_idx`` is the first token after the maze.
    """
    r = int(toks[idx])
    c = int(toks[idx + 1])
    idx += 2
    w = c + 2
    n = (r + 2) * w
    grid = bytearray(n)
    # Pad the border with walls (1); interior defaults to open (0).
    for y in range(r + 2):
        grid[y * w] = 1
        grid[y * w + w - 1] = 1
    for x in range(w):
        grid[x] = 1
        grid[(r + 1) * w + x] = 1
    s = e = -1
    for y in range(r):
        row = toks[idx]
        idx += 1
        base = (y + 1) * w + 1
        grid[base:base + c] = row.translate(_WALL_TABLE)
        j = row.find(b'S')
        if j >= 0:
            s = base + j
        j = row.find(b'E')
        if j >= 0:
            e = base + j
    return grid, s, e, w, idx


def solve_maze(grid, s, e, w):
    """Bidirectional BFS on a flat padded grid; -1 when unreachable.

    Distances share one array: positive from S, negative from E, so a
    cell first touched by both sides yields the meeting length. A maze
    missing S or E (invalid input) is unreachable rather than an index
    error: ``-1`` doubles as a flat index in Python, so it must be
    rejected before any array access.
    """
    if s < 0 or e < 0:
        return -1
    if s == e:
        return 0
    dist = [0] * len(grid)
    dq_s = deque([s])
    dq_e = deque([e])
    dist[s] = 1
    dist[e] = -1
    # Bind hot locals once; this loop runs once per visited cell.
    g = grid
    d = dist
    pop_s = dq_s.popleft
    pop_e = dq_e.popleft
    while dq_s and dq_e:
        # Expand the smaller frontier.
        if len(dq_s) <= len(dq_e):
            dq, sign, pop = dq_s, 1, pop_s
        else:
            dq, sign, pop = dq_e, -1, pop_e
        v = pop()
        dv = d[v]
        nd = dv + sign  # distance of neighbours from this side, encoded
        for nb in (v - 1, v + 1, v - w, v + w):
            if g[nb]:
                continue
            dn = d[nb]
            if dn == 0:
                d[nb] = nd
                dq.append(nb)
            elif (dn < 0) != (dv < 0):
                # Met the other side: |dn|-1 + |dv|-1 + 1 steps.
                return (dv if dv > 0 else -dv) + (dn if dn > 0 else -dn) - 1
    return -1


def solve_all(data):
    """Solve every maze in ``data``; returns the answer bytes.

    Blank lines anywhere (including a trailing one) are ignored because
    the input is split on whitespace. Empty input yields no answers.
    """
    toks = data.split()
    if not toks:
        return b""
    t = int(toks[0])
    idx = 1
    out = []
    for _ in range(t):
        grid, s, e, w, idx = parse_maze(toks, idx)
        out.append(str(solve_maze(grid, s, e, w)))
    return ("\n".join(out) + "\n").encode()


def find_case_file(in_dir="/input"):
    """Return the path of the first ``.in`` file in ``in_dir``, or None."""
    try:
        for name in os.listdir(in_dir):
            if name.endswith(".in"):
                return os.path.join(in_dir, name)
    except OSError:
        return None
    return None


def main():
    in_file = find_case_file()
    if in_file is not None:
        with open(in_file, "rb") as f:
            data = f.read()
        result = solve_all(data)
        os.makedirs("/output", exist_ok=True)
        out_name = os.path.basename(in_file)[:-3] + ".out"
        with open(os.path.join("/output", out_name), "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()

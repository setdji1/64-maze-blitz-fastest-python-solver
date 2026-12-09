"""Fastest Python solver for 64-Maze Blitz (make.fun).

Reads a batch of mazes from /input/<id>.in and writes one shortest-path
length per maze to /output/<id>.out (4-directional moves, -1 when
unreachable). When /input holds no case file it falls back to reading
stdin and writing stdout, so the listing's sample check also works.

Speed: flat padded grid, bytes.translate for wall mapping, and a
bidirectional BFS over a single sign-encoded distance array (positive
distances from S, negative from E), expanding the smaller frontier.
"""
import os
import sys
from collections import deque

_WALL_TABLE = bytes(1 if i == 35 else 0 for i in range(256))  # '#' -> 1


def solve_maze(grid, dist, s, e, w):
    """Bidirectional BFS on a flat padded grid. grid: bytearray, 1 = wall."""
    if s == e:
        return 0
    dq_s = deque([s])
    dq_e = deque([e])
    dist[s] = 1
    dist[e] = -1
    while dq_s and dq_e:
        # Expand the smaller frontier.
        if len(dq_s) <= len(dq_e):
            dq, sign = dq_s, 1
        else:
            dq, sign = dq_e, -1
        v = dq.popleft()
        dv = dist[v]
        nd = dv + sign  # distance of neighbours from this side, encoded
        for nb in (v - 1, v + 1, v - w, v + w):
            if grid[nb]:
                continue
            d = dist[nb]
            if d == 0:
                dist[nb] = nd
                dq.append(nb)
            elif (d < 0) != (dv < 0):
                # Met the other side: |d|-1 + |dv|-1 + 1 steps.
                return (dv if dv > 0 else -dv) + (d if d > 0 else -d) - 1
    return -1


def solve_all(data):
    toks = data.split()
    t = int(toks[0])
    idx = 1
    out = []
    for _ in range(t):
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
        dist = [0] * n
        out.append(str(solve_maze(grid, dist, s, e, w)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = "/input"
    in_file = None
    try:
        for name in os.listdir(in_dir):
            if name.endswith(".in"):
                in_file = os.path.join(in_dir, name)
                break
    except OSError:
        pass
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

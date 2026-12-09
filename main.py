"""Fast batch maze solver: minimum 4-directional steps from 'S' to 'E'.

Reads a batch of mazes either from <input>/<id>.in (grading mode, writes
answers to <output>/<id>.out) or from stdin (sample-check mode, prints
answers to stdout). <input> and <output> are /input and /output in the
grader's container, or MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR where the
harness hands them over in environment variables instead.

Input format: first line T, then per maze a line "R C" followed by R lines
of exactly C characters ('.', '#', 'S', 'E'). Output: one integer per
maze, or -1 when 'E' is unreachable.

Speed design: each maze is searched with a whole-grid bitset BFS -- the
entire grid is one Python int, so one layer expands with a few C-level
big-int shifts/ors (about 4-5x faster than a per-cell deque BFS on open
and random mazes). A long winding corridor needs one layer per step, so
if the bitset search passes a layer budget it falls back to a flat
list-queue BFS (walls baked into the visited array, goal checked at pop
time), which is faster there.
"""

import os
import sys

WALL = 35  # ord('#')
# '.'/'S'/'E' -> '1' (open), '#' -> '0' (wall), for int(row, 2) masks.
TRANS = bytes.maketrans(b'.#SE', b'1001')
# For the flat fallback: '#' -> 1 (blocked), everything else -> 0.
SEEN_TABLE = bytes.maketrans(
    bytes(range(256)), bytes(1 if i == WALL else 0 for i in range(256)))


def solve_flat(rows, start_r, start_c, goal_r, goal_c, nrows, ncols):
    """Flat list-queue BFS over a grid padded with wall rows/columns."""
    width = ncols + 1
    grid = bytearray(b'#' * width)
    for row in rows:
        grid += row
        grid.append(WALL)
    grid += b'#' * width
    start = (start_r + 1) * width + start_c
    goal = (goal_r + 1) * width + goal_c
    seen = bytearray(grid.translate(SEEN_TABLE))
    seen[start] = 1
    queue = [start]
    head = 0
    dist = 0
    while head < len(queue):
        end = len(queue)
        while head < end:
            pos = queue[head]
            head += 1
            if pos == goal:
                return dist
            nb = pos - 1
            if not seen[nb]:
                seen[nb] = 1
                queue.append(nb)
            nb = pos + 1
            if not seen[nb]:
                seen[nb] = 1
                queue.append(nb)
            nb = pos - width
            if not seen[nb]:
                seen[nb] = 1
                queue.append(nb)
            nb = pos + width
            if not seen[nb]:
                seen[nb] = 1
                queue.append(nb)
        dist += 1
    return -1


def solve_maze(rows, nrows, ncols):
    """Shortest S->E steps for one maze, or -1 if unreachable."""
    width = ncols + 1  # bits per row, including one guard bit
    open_mask = 0
    sr = sc = er = ec = -1
    for r in range(nrows):
        row = rows[r]
        open_mask |= int(row.translate(TRANS), 2) << (r * width)
        j = row.find(b'S')
        if j >= 0:
            sr, sc = r, j
        j = row.find(b'E')
        if j >= 0:
            er, ec = r, j
    sbit = 1 << (sr * width + (ncols - 1 - sc))
    ebit = 1 << (er * width + (ncols - 1 - ec))
    # Bitset BFS. A layer costs O(grid bits) in C, so on a long corridor
    # (one layer per step) it loses to the flat BFS; bail out early then.
    budget = open_mask.bit_count() // 16
    if budget < 150:
        budget = 150
    unvis = open_mask ^ sbit
    frontier = sbit
    dist = 0
    while frontier:
        dist += 1
        f = frontier
        nxt = ((f << 1) | (f >> 1) | (f << width) | (f >> width)) & unvis
        if nxt & ebit:
            return dist
        if not nxt:
            return -1
        if dist >= budget:
            break
        unvis ^= nxt
        frontier = nxt
    return solve_flat(rows, sr, sc, er, ec, nrows, ncols)


def solve(data):
    toks = data.split()
    total = int(toks[0])
    idx = 1
    answers = []
    for _ in range(total):
        nrows = int(toks[idx])
        ncols = int(toks[idx + 1])
        idx += 2
        answers.append(str(solve_maze(toks[idx:idx + nrows], nrows, ncols)))
        idx += nrows
    return answers


def main():
    # The harness mounts the case's input/output directories at /input and
    # /output in a container, and hands them over as MAKEFUN_INPUT_DIR /
    # MAKEFUN_OUTPUT_DIR on drivers that run the entry on the host.
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    in_files = []
    try:
        in_files = [n for n in os.listdir(input_dir) if n.endswith('.in')]
    except OSError:
        in_files = []
    if in_files:
        name = in_files[0]
        with open(input_dir + '/' + name, 'rb') as f:
            data = f.read()
        out_path = output_dir + '/' + name[:-3] + '.out'
        answers = solve(data)
        os.makedirs(output_dir, exist_ok=True)
        with open(out_path, 'wb') as f:
            f.write(('\n'.join(answers) + '\n').encode())
    else:
        data = sys.stdin.buffer.read()
        answers = solve(data)
        sys.stdout.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()

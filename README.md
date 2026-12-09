# 64-Maze Blitz — Fast Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hachiko66/maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hachiko66/maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Finds the fewest 4-directional steps from `S` to `E` in a batch of grid
mazes, or `-1` when `E` is unreachable. Written for the make.fun bounty
"64-Maze Blitz: Fastest Python Solver Wins".

## How to run

Grading mode (as the grader runs it — reads the batch file, writes answers):

```sh
python3 main.py        # reads /input/<id>.in, writes /output/<id>.out
                       # (or MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when
                       # the harness hands the directories over that way)
```

Sample-check mode (no `/input` file present — reads stdin, prints stdout):

```sh
python3 main.py < sample.txt
```

## Input / output

Input: first line `T` (1–64 mazes), then per maze a line `R C` followed by
`R` lines of exactly `C` characters (`.`, `#`, `S`, `E`). Output: one
integer per maze, in input order.

Sample:

```text
2
4 5
S.#..
..#..
.#..E
.....
3 3
S#E
###
...
```

gives

```text
8
-1
```

## How it is fast

- **Whole-grid bitset BFS.** The grid is a single Python `int` (one bit
  per cell, plus a guard bit per row). One BFS layer expands with a few
  C-level big-int shifts and ors, so open and random mazes run about
  4–5x faster than a per-cell deque BFS.
- **Flat-BFS fallback.** A long winding corridor needs one bitset layer
  per step, where the bitset loses. If the search passes a layer budget
  (proportional to the number of open cells) it falls back to a flat
  list-queue BFS with walls baked into the visited array.
- **Fast parsing.** The whole input is split once with `bytes.split`;
  row masks are built with `bytes.translate` + `int(..., 2)`.

Python 3.13, standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?ref=hachiko&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>

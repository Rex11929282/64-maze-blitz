# 64-Maze Blitz solver

A fast, exact shortest-path solver for batches of grid mazes, written in
pure Python (standard library only). For each maze it finds the fewest
4-directional steps from `S` to `E`, or `-1` when `E` is unreachable.

## How it works

- Whole-input tokenisation with `bytes.split()`.
- Large mazes use a bitboard breadth-first search: the whole frontier
  lives in one Python big int, and each level expands with a few
  shifts, column masks and ANDs executed in C.
- Small mazes, and long snake-like corridors where the bitboard search
  would need too many levels, fall back to a level-by-level BFS on a
  wall-padded flat grid with visited cells marked in place.
- Dual I/O: grading mode reads `/input/<id>.in` and writes
  `/output/<id>.out` (directories overridable via `MAKEFUN_INPUT_DIR`
  and `MAKEFUN_OUTPUT_DIR`); otherwise it reads a batch from stdin and
  writes answers to stdout.

## Run it

Sample mode:

```bash
python3 main.py < sample.txt
```

Expected output:

```text
8
-1
```

Grading mode:

```bash
python3 main.py
```

## Status

Prepared locally for the make.fun "64-Maze Blitz: Fastest Python Solver
Wins" bounty (free entry, closes 2026-12-15 09:00 Asia/Taipei).
Not yet submitted: submission needs the owner's make.fun account,
a public repository, and the platform's transcript requirements to be
confirmed first.

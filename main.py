#!/usr/bin/env python3
"""Fast exact shortest-path solver for batches of grid mazes.

Input format:
    T
    R C
    R rows of C characters ('.', '#', 'S', 'E')
    ... repeated T times

For each maze, print the minimum number of 4-directional steps from
'S' to 'E', or -1 when 'E' is unreachable.

Grading mode reads /input/<id>.in and writes /output/<id>.out.
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override those directories.
When no input directory with .in files is present, the solver reads a
batch from stdin and writes answers to stdout (the public sample mode).
"""

import os
import sys
from pathlib import Path

WALL = 35  # ord('#')

# Translate maze bytes to a binary string: walls become '0', every
# other cell ('.', 'S', 'E') becomes '1'.
_BIT_TABLE = bytes(48 if i == WALL else 49 for i in range(256))

# Column masks per (rows, cols), built once and reused across a batch.
_MASK_CACHE = {}


def _column_masks(rows, cols):
    key = (rows, cols)
    masks = _MASK_CACHE.get(key)
    if masks is None:
        not_first_col = int((b"0" + b"1" * (cols - 1)) * rows, 2)
        not_last_col = int((b"1" * (cols - 1) + b"0") * rows, 2)
        masks = (not_first_col, not_last_col)
        _MASK_CACHE[key] = masks
    return masks


def _solve_bitboard(row_bytes, rows, cols, start_pos, exit_pos):
    """Breadth-first search with the whole frontier in one big int.

    Bit (rows*cols-1-p) represents cell p in row-major order, so moving
    right/down shifts right and moving left/up shifts left. Column
    masks stop horizontal moves wrapping between rows.

    Returns the distance, -1 if unreachable, or None if the search
    exceeds the level cap (a long snake-like corridor), in which case
    the caller falls back to the plain BFS.
    """
    cells = rows * cols
    open_mask = int(b"".join(row_bytes).translate(_BIT_TABLE), 2)
    not_first_col, not_last_col = _column_masks(rows, cols)
    frontier = 1 << (cells - 1 - start_pos)
    exit_bit = 1 << (cells - 1 - exit_pos)
    visited = frontier
    distance = 0

    while frontier:
        frontier = (
            ((frontier >> 1) & not_first_col)
            | ((frontier << 1) & not_last_col)
            | (frontier >> cols)
            | (frontier << cols)
        ) & open_mask & ~visited
        if not frontier:
            return -1
        distance += 1
        if frontier & exit_bit:
            return distance
        if distance > 800:
            return None
        visited |= frontier
    return -1


def _solve_plain(row_bytes, rows, cols, start_pos, exit_pos):
    """Level-by-level BFS on a wall-padded flat grid."""
    width = cols + 2
    grid = bytearray(b"#" * (width * (rows + 2)))
    for r, row in enumerate(row_bytes):
        base = (r + 1) * width + 1
        grid[base:base + cols] = row[:cols]

    start = (start_pos // cols + 1) * width + (start_pos % cols) + 1
    target = (exit_pos // cols + 1) * width + (exit_pos % cols) + 1

    grid[start] = WALL
    frontier = [start]
    distance = 0
    g = grid
    w = width

    while frontier:
        distance += 1
        next_frontier = []
        append = next_frontier.append
        for cell in frontier:
            for nb in (cell - 1, cell + 1, cell - w, cell + w):
                if nb == target:
                    return distance
                if g[nb] != WALL:
                    g[nb] = WALL
                    append(nb)
        frontier = next_frontier
    return -1


def solve_batch(data: bytes) -> bytes:
    tokens = data.split()
    if not tokens:
        return b""

    answers = []
    pos = 0
    total = len(tokens)
    maze_count = int(tokens[pos])
    pos += 1

    for _ in range(maze_count):
        if pos + 1 >= total:
            break
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2

        row_bytes = tokens[pos:pos + rows]
        pos += rows
        if len(row_bytes) < rows:
            answers.append("-1")
            continue

        start_pos = -1
        exit_pos = -1
        for r, row in enumerate(row_bytes):
            s_at = row.find(b"S")
            if s_at != -1:
                start_pos = r * cols + s_at
            e_at = row.find(b"E")
            if e_at != -1:
                exit_pos = r * cols + e_at

        if start_pos == -1 or exit_pos == -1:
            answers.append("-1")
            continue

        result = None
        if rows * cols >= 2500:
            result = _solve_bitboard(row_bytes, rows, cols, start_pos, exit_pos)
        if result is None:
            result = _solve_plain(row_bytes, rows, cols, start_pos, exit_pos)
        answers.append(str(result))

    return ("\n".join(answers) + "\n").encode()


def main() -> int:
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

    input_files = []
    if input_dir.is_dir():
        input_files = sorted(input_dir.glob("*.in"))

    if input_files:
        output_dir.mkdir(parents=True, exist_ok=True)
        for input_file in input_files:
            result = solve_batch(input_file.read_bytes())
            (output_dir / (input_file.stem + ".out")).write_bytes(result)
        return 0

    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.buffer.write(solve_batch(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

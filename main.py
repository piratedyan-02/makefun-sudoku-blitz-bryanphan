#!/usr/bin/env python3
"""Fast deterministic Sudoku solver.

Entry for the make.fun bounty "Sudoku Blitz: Fastest 64-Grid Solver Wins"
($2.50, 3 paid places, 1st $1.25,
https://make.fun/bounty/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1),
by @piratedyan-02.

Reads stdin: first line is T, the number of puzzles (1..64), then T lines,
each an 81-character string, one 9x9 puzzle in row-major order ('1'-'9'
givens, '.' or '0' for empty cells). Every puzzle has a unique solution.
Prints T lines, each the solved 81-character digit string.

Method: 9-bit masks per row/column/box, naked-single propagation to a fixed
point, hidden-single propagation at the root, then MRV backtracking trying
candidate digits in ascending order. Pure Python 3.13 stdlib, no network,
no randomness, no wall-clock use, so two runs on the same input write
identical bytes.
"""
import sys

FULL = 0x1FF
ROW = [i // 9 for i in range(81)]
COL = [i % 9 for i in range(81)]
BOX = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]
UNITS = []
for r in range(9):
    UNITS.append([r * 9 + c for c in range(9)])
for c in range(9):
    UNITS.append([r * 9 + c for r in range(9)])
for br in range(3):
    for bc in range(3):
        UNITS.append([(br * 3 + dr) * 9 + bc * 3 + dc for dr in range(3) for dc in range(3)])


def solve_one(puzzle):
    grid = [0] * 81
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    empties = []
    for i, ch in enumerate(puzzle):
        if ch == "." or ch == "0":
            empties.append(i)
        else:
            d = ord(ch) - 48
            bit = 1 << (d - 1)
            grid[i] = d
            rows[ROW[i]] |= bit
            cols[COL[i]] |= bit
            boxes[BOX[i]] |= bit

    def cand_mask(i):
        return FULL & ~(rows[ROW[i]] | cols[COL[i]] | boxes[BOX[i]])

    def place(i, d):
        bit = 1 << (d - 1)
        grid[i] = d
        rows[ROW[i]] |= bit
        cols[COL[i]] |= bit
        boxes[BOX[i]] |= bit

    def unplace(i, d):
        bit = 1 << (d - 1)
        grid[i] = 0
        rows[ROW[i]] &= ~bit
        cols[COL[i]] &= ~bit
        boxes[BOX[i]] &= ~bit

    def search(empties, depth=0):
        placed = []
        while True:
            progress = False
            remaining = []
            for i in empties:
                m = cand_mask(i)
                if m == 0:
                    for j, d in reversed(placed):
                        unplace(j, d)
                    return False
                if m & (m - 1) == 0:
                    d = m.bit_length()
                    place(i, d)
                    placed.append((i, d))
                    progress = True
                else:
                    remaining.append(i)
            empties = remaining
            if not empties:
                return True
            if not progress:
                if depth > 0:
                    break
                # Hidden singles (root only), one pass per unit over empty cells.
                found = None
                for unit in UNITS:
                    cnt = [0] * 9
                    cell = [0] * 9
                    for i in unit:
                        if grid[i]:
                            continue
                        m = cand_mask(i)
                        while m:
                            bit = m & -m
                            d = bit.bit_length() - 1
                            cnt[d] += 1
                            cell[d] = i
                            m ^= bit
                    for d in range(9):
                        if cnt[d] == 1:
                            found = (cell[d], d + 1)
                            break
                    if found:
                        break
                if found:
                    i, d = found
                    place(i, d)
                    placed.append((i, d))
                    empties = [x for x in empties if x != i]
                    continue
                break
        if not empties:
            return True
        best_i = None
        best_m = 0
        best_n = 10
        for i in empties:
            m = cand_mask(i)
            n = m.bit_count()
            if n < best_n:
                best_i, best_m, best_n = i, m, n
                if n == 2:
                    break
        rest = [i for i in empties if i != best_i]
        m = best_m
        while m:
            bit = m & -m
            d = bit.bit_length()
            place(best_i, d)
            if search(rest, depth + 1):
                return True
            unplace(best_i, d)
            m ^= bit
        for j, d in reversed(placed):
            unplace(j, d)
        return False

    if not search(empties):
        raise ValueError("no solution for puzzle: " + puzzle)
    return "".join(chr(48 + d) for d in grid)


def main():
    lines = [ln.strip() for ln in sys.stdin.read().splitlines()]
    lines = [ln for ln in lines if ln]
    if not lines:
        return
    if len(lines[0]) == 81:
        grids = lines
    else:
        n = int(lines[0])
        grids = lines[1:1 + n]
        if len(grids) < n:
            raise ValueError("expected %d puzzle lines, got %d" % (n, len(grids)))
    out = []
    for g in grids:
        if len(g) != 81:
            raise ValueError("each puzzle must be one line of 81 characters")
        for ch in g:
            if ch != "." and ch != "0" and not ("1" <= ch <= "9"):
                raise ValueError(
                    "each puzzle must use digits 1-9 and . or 0 for blanks"
                )
        out.append(solve_one(g))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

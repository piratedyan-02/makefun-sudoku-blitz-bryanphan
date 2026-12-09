[![make.fun](https://make.fun/badge/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1.svg)](https://make.fun/bounty/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1)
[![Rank](https://make.fun/badge/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1/piratedyan-02/makefun-sudoku-blitz-bryanphan/rank.svg)](https://make.fun/bounty/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1)
[![Reward](https://make.fun/badge/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1/piratedyan-02/makefun-sudoku-blitz-bryanphan/reward.svg)](https://make.fun/bounty/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1)

# Sudoku Blitz: Fastest 64-Grid Solver Wins

Entry for the make.fun bounty **"Sudoku Blitz: Fastest 64-Grid Solver Wins"**
($2.50, 3 paid places, 1st $1.25, https://make.fun/bounty/u-bryanphan-sudoku-blitz-fastest-64-grid-solver-wins-c49fbaf1),
by @piratedyan-02. Closes Dec 14 09:00 UTC / 16:00 WIB. Entry fee $0.50
— the user's decision whether to pay it.

A single Python 3.13 program (`main.py`, standard library only, offline)
that reads a batch of 9x9 Sudoku puzzles from stdin — first line is T
(1..64), then T lines, each an 81-character string in row-major order
('1'-'9' givens, '.' or '0' for empty cells) — and writes T lines, each
the solved 81-digit puzzle. Every puzzle has a unique solution; entries
rank on fastest total CPU time across repeated timed runs.

```sh
python3 main.py < sample.txt
# 534678912672195348198342567859761423426853791713924856961537284287419635345286179
# 519748632783652419426139875357986241264317598198524367975863124832491756641275983
```

## Approach: bitmask + propagation + MRV backtracking

Each row, column and 3x3 box is a 9-bit mask of used digits, so a cell's
candidates are `0x1FF & ~(row | col | box)` — O(1) per cell. Naked singles
are propagated to a fixed point before every branch (most ordinary
puzzles collapse with zero backtracking), hidden singles are tried at the
root, and branching picks the minimum-remaining-values (MRV) cell, trying
candidate digits in ascending order. The board and masks are mutated in
place and undone on backtrack (explicit place/unplace, no board copies per
node), so the search is fully deterministic: two runs on the same input
write identical bytes.

## Verify

```sh
python3 check_sample.py   # sample output matches the bounty description
python3 main.py < sample.txt | md5sum   # run twice, outputs identical
```

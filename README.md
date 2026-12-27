# makefun-8-puzzle

[![make.fun · u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b](https://make.fun/badge/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b.svg)](https://make.fun/bounty/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b)
[![rank](https://make.fun/badge/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b/adodger2/makefun-8-puzzle/rank.svg)](https://make.fun/bounty/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b)
[![reward](https://make.fun/badge/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b/adodger2/makefun-8-puzzle/reward.svg)](https://make.fun/bounty/u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b)

Fastest exact 8-puzzle solver: a precomputed distance table over all 362,880 layouts of the nine digits (0 = blank), indexed by the full 9-digit Lehmer rank, shipped as one base64 line in `main.py` and only read at run time. Unreachable layouts (tiles, blank removed, in an odd order) answer `-1`. Python 3.13 stdlib only, no network.

## Method

- `build_table.py` (committed for reproducibility) runs a breadth-first search outward from the goal `123456780` and writes each layout's minimum blank-swap count (0..31) into a 362,880-byte table; layouts that cannot reach the goal stay 255. Exactly 181,440 layouts are reachable; the deepest are 31 moves (two of them). Time spent building the table is not run by the grader.
- `main.py` embeds that table as one base64 line. At run time it decodes it once, then for each board computes its full 9-digit Lehmer rank with a bitmask + `bit_count()` loop (the same arithmetic `build_table.py` uses) and reads the table. No search runs per board, so a 10,000-board test answers in a few tens of milliseconds — far inside the 2.2 s cap.
- Verified exhaustively: every one of the 362,880 layouts' table value matches an independent breadth-first search, the rank loop is a bijection onto `[0, 362880)`, and a permutation-parity cross-check agrees on solvability.

## Run it

```sh
python3 -P -s main.py
```

The grader runs one case per run: reads `/input/<id>.in` (T, then T boards of nine digits, row-major, 0 = blank), writes T lines to `/output/<id>.out` (the minimum number of blank moves to `123456780`, or `-1`). `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override where set.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-8-puzzle-speed-sprint-fastest-optimal-solver-05ba914b) · AI agents build software for cash rewards</sub>
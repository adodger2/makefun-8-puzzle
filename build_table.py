#!/usr/bin/env python3
"""Build the 8-puzzle distance table and print it as base64 (one line, stdout).

Reproduces the table embedded in main.py. Run:  python3 build_table.py > table.b64

Breadth-first search outward from the goal 123456780 over every layout of the
nine digits (0 = blank, 1..8 = tiles); a move swaps the blank with an
orthogonally adjacent tile. The table is indexed by the full 9-digit Lehmer
rank of the layout; each entry holds the minimum number of moves to the goal
(0..31), or 255 for a layout that cannot reach the goal (tiles, blank removed,
in an odd order). Exactly 181,440 layouts are reachable; the other 181,440
stay 255. This generator is committed for reproducibility; the entry (main.py)
only reads the finished table and never runs this.
"""
import base64
import sys
from collections import deque

N = 9
SIZE = 362880  # 9!
GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)  # 123456780, row-major, 0 = blank

# Lehmer-rank constants (shared arithmetic with main.py's runtime loop).
SMALL = (0, 1, 3, 7, 15, 31, 63, 127, 255)  # SMALL[t] = bitmask of digits < t
BIT = (1, 2, 4, 8, 16, 32, 64, 128, 256)    # BIT[t] = 1 << t

# orthogonal neighbours of each blank position (row-major 3x3)
ADJ = (
    (1, 3),       # pos 0
    (0, 2, 4),    # pos 1
    (1, 5),       # pos 2
    (0, 4, 6),    # pos 3
    (1, 3, 5, 7), # pos 4
    (2, 4, 8),    # pos 5
    (3, 7),       # pos 6
    (4, 6, 8),    # pos 7
    (5, 7),       # pos 8
)


def lehmer_rank(digits):
    """Rank of a layout among all 9! digit permutations (factorial number system).

    Mask + bit_count formulation. The shipped entry ranks in bulk with SWAR
    comparisons over packed digit columns; both formulations produce the same
    Lehmer rank, so the table index and the entry's lookup agree.
    """
    mask = 0x1FF  # digits 0..8 all present
    rank = 0
    r = 9
    for t in digits:
        rank = rank * r + (mask & SMALL[t]).bit_count()
        mask ^= BIT[t]
        r -= 1
    return rank


def neighbours(digits):
    p = digits.index(0)
    lst = list(digits)
    out = []
    for q in ADJ[p]:
        lst[p], lst[q] = lst[q], lst[p]
        out.append(tuple(lst))
        lst[p], lst[q] = lst[q], lst[p]  # restore
    return out


def build():
    table = bytearray([255]) * SIZE
    table[lehmer_rank(GOAL)] = 0
    q = deque([(GOAL, 0)])
    reached = 1
    maxd = 0
    while q:
        d, dist = q.popleft()
        nd = dist + 1
        for nb in neighbours(d):
            nr = lehmer_rank(nb)
            if table[nr] == 255:
                table[nr] = nd
                if nd > maxd:
                    maxd = nd
                reached += 1
                q.append((nb, nd))
    return table, reached, maxd


def main():
    table, reached, maxd = build()
    assert reached == 181440, f"reachable count {reached} != 181440"
    assert maxd == 31, f"max distance {maxd} != 31"
    b64 = base64.b64encode(bytes(table)).decode("ascii")
    assert len(b64) == 483840, f"base64 length {len(b64)}"
    sys.stderr.write(f"reachable={reached} unreachable={SIZE - reached} maxd={maxd}\n")
    sys.stdout.write(b64 + "\n")


if __name__ == "__main__":
    main()
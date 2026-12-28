"""8-Puzzle Speed Sprint: fastest exact optimal solver.

Minimum blank-swaps to the goal 123456780, or -1 when a layout cannot
reach it.

Method: a precomputed distance table over all 362,880 layouts of the nine
digits (0 = blank), indexed by the full 9-digit Lehmer rank. The table was
built by build_table.py (committed in this repository) with a breadth-first
search outward from the goal; it ships here as a raw 362,880-byte file
(table.bin) and is only read at run time, never rebuilt. Unreachable layouts
(tiles, blank removed, in an odd order) hold 255.

Ranking is done in bulk instead of per board. The brief's input layout is
fixed (T on the first line, then T boards of nine digits, one line feed per
line, no other spaces), so the nine digit columns fall out of nine stride
slices of the raw bytes at C speed. Each column is packed into a big integer,
one byte per board. The Lehmer digit c_i(b) = #{j > i : d_j(b) < d_i(b)} is
then a sum of whole-column SWAR comparisons: for bytes a, b in [0,127],
((a | 0x80) - b) has its high bit set exactly when a >= b, and with all nine
digits distinct that high bit is [d_j < d_i]. The per-board rank is assembled
with a Horner sweep over 32-bit lanes (one lane per board); every lane stays
below 2^32, so no carry crosses a lane boundary and the whole sweep is a
handful of big-integer operations. Ranks are unpacked with a builtin
memoryview cast (no module import) and the answers are looked up and joined in
bulk. Each test: read /input/<id>.in, answer each board from the table, write
T lines to /output/<id>.out.

Import discipline: the only import is os, which the interpreter preloads, so
this entry pays no module-load cost. In particular it does not import array or
struct: loading those C extensions costs milliseconds on a cold container,
which would dwarf the few-millisecond compute. memoryview is a builtin type
and needs no import.
"""
import os


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = os.listdir(ind)[0]
    tid = fn[:-3] if fn.endswith(".in") else fn
    with open(os.path.join(ind, fn), "rb") as fh:
        data = fh.read()

    # The distance table ships as a raw file in the repository (362,880 bytes,
    # under the 1 MiB limit). Reading it is timed; at ~39 us per run that is
    # far cheaper than decoding an embedded base64 blob (~417 us). The repo
    # directory is named by MAKEFUN_BOT_DIR; __file__ is the fallback.
    bot = os.environ.get("MAKEFUN_BOT_DIR")
    if not bot:
        bot = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(bot, "table.bin"), "rb") as fh:
        table = fh.read()

    hlen = data.index(b"\n") + 1
    T = int(data[:hlen - 1])

    # Nine digit columns by stride slicing: the layout guarantees ten bytes per
    # board (nine digits + one line feed), so data[hlen+i::10] is the i-th digit
    # of every board, compacted to T bytes at C speed.
    cols = [data[hlen + i::10] for i in range(9)]
    D = [int.from_bytes(c, "little") for c in cols]
    H = int.from_bytes(b"\x80" * T, "little")   # 0x80 in every byte
    LM = int.from_bytes(b"\x01" * T, "little")  # 0x01 in every byte (bit 0)

    # c_i(b) = #{j > i : d_j(b) < d_i(b)}. For bytes a, b in [0,127] the
    # subtraction (a | 0x80) - b never borrows across bytes and its high bit is
    # set exactly when a >= b; the nine digits of a board are distinct, so that
    # high bit is [d_j < d_i]. Shifting by 7 and masking bit 0 normalises each
    # comparison to a 0/1 byte, and summing the columns gives c_i (<= 8 per
    # byte, so no carry leaves a byte).
    C = [0] * 9
    for i in range(8):
        di_h = D[i] | H
        s = 0
        for j in range(i + 1, 9):
            s += ((di_h - D[j]) >> 7) & LM
        C[i] = s

    # Horner sweep over 32-bit lanes (one lane per board). Expand each c_i from
    # an 8-bit lane to a 32-bit lane with a strided bytearray write, then
    # rank = c_0; rank = rank*8 + c_1; ... ; rank = rank*1 + c_8. The largest
    # lane value is the final rank (< 362,880) and the largest product is
    # 362,880 * 8 < 2^32, so no carry crosses a lane boundary.
    C32 = []
    for i in range(9):
        ba = bytearray(4 * T)
        ba[0::4] = C[i].to_bytes(T, "little")
        C32.append(int.from_bytes(ba, "little"))
    R = C32[0]
    for i in range(1, 9):
        R = R * (9 - i) + C32[i]
    # Unpack the 32-bit lanes with a builtin memoryview cast: no module import,
    # and iterating the cast view yields the per-board ranks directly. The rank
    # bytes are little-endian and the pinned image is x86-64 (little-endian), so
    # the native 'I' format reads them back correctly.
    ranks = memoryview(R.to_bytes(4 * T, "little")).cast("I")

    # Answer bytes: distances 0..31 in decimal, 255 (unreachable) as "-1".
    ans = [b""] * 256
    for d in range(32):
        ans[d] = str(d).encode()
    ans[255] = b"-1"

    res = b"\n".join(map(ans.__getitem__, map(table.__getitem__, ranks)))
    res += b"\n"
    with open(os.path.join(outd, tid + ".out"), "wb") as fh:
        fh.write(res)


main()
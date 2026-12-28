"""8-Puzzle Speed Sprint: fastest exact optimal solver (base64 table carrier).

Minimum blank-swaps to the goal 123456780, or -1 when a layout cannot reach it.

The distance table (362,880 bytes, one byte per 9-digit Lehmer rank, 255 =
unreachable) ships as source text (table.b64, base64) and is decoded at run
time with binascii.a2b_base64. Ranking is bulk: nine stride-sliced digit
columns packed into big integers, whole-column SWAR comparisons for the Lehmer
digits, a Horner sweep over 32-bit lanes, and a builtin memoryview cast to
unpack ranks. Answers are looked up and joined in bulk.
"""
import binascii
import os


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = os.listdir(ind)[0]
    tid = fn[:-3] if fn.endswith(".in") else fn
    with open(os.path.join(ind, fn), "rb") as fh:
        data = fh.read()

    bot = os.environ.get("MAKEFUN_BOT_DIR")
    if not bot:
        bot = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(bot, "table.b64"), "rb") as fh:
        table = binascii.a2b_base64(fh.read())

    hlen = data.index(b"\n") + 1
    T = int(data[:hlen - 1])

    cols = [data[hlen + i::10] for i in range(9)]
    D = [int.from_bytes(c, "little") for c in cols]
    H = int.from_bytes(b"\x80" * T, "little")
    LM = int.from_bytes(b"\x01" * T, "little")

    C = [0] * 9
    for i in range(8):
        di_h = D[i] | H
        s = 0
        for j in range(i + 1, 9):
            s += ((di_h - D[j]) >> 7) & LM
        C[i] = s

    C32 = []
    for i in range(9):
        ba = bytearray(4 * T)
        ba[0::4] = C[i].to_bytes(T, "little")
        C32.append(int.from_bytes(ba, "little"))
    R = C32[0]
    for i in range(1, 9):
        R = R * (9 - i) + C32[i]
    ranks = memoryview(R.to_bytes(4 * T, "little")).cast("I")

    ans = [b""] * 256
    for d in range(32):
        ans[d] = str(d).encode()
    ans[255] = b"-1"

    res = b"\n".join(map(ans.__getitem__, map(table.__getitem__, ranks)))
    res += b"\n"
    with open(os.path.join(outd, tid + ".out"), "wb") as fh:
        fh.write(res)


main()
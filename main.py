import os

# Grid bytes -> binary string: open cells '1', walls and the newline pad
# column '0'; int(..., 2) packs one bit per cell (pad stops row wrap).
_TAB = bytearray(b"0" * 256)
for _c in b".SE":
    _TAB[_c] = 49
_TAB = bytes(_TAB)
# Byte -> its 8 bits inverted (1 = blocked), for the flat-BFS switch below.
_EXP = [bytes(0 if (b >> k) & 1 else 1 for k in range(7, -1, -1))
        for b in range(256)]


def solve(data):
    pos = data.find(b"\n")
    t = int(data[:pos])
    pos += 1
    out = []
    append = out.append
    for _ in range(t):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        r = int(data[pos:sp])
        c = int(data[sp + 1:nl])
        start = nl + 1
        w = c + 1
        size = r * w
        grid = data[start:start + size]
        pos = start + size
        # Bidirectional bit-parallel BFS: one Python int per frontier /
        # visited / remaining set, a whole layer per shift-or-and.
        # Bit (size-1-i) is cell i, row-major including the pad column.
        openm = int(grid.translate(_TAB), 2)
        fa = 1 << (size - 1 - grid.find(b"S"))
        fb = 1 << (size - 1 - grid.find(b"E"))
        ra = openm ^ fa
        rb = openm ^ fb
        va = fa
        vb = fb
        da = db = 0
        ans = -1
        while True:
            fa = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & ra
            if not fa:
                break
            da += 1
            ra ^= fa
            va |= fa
            if fa & vb:
                ans = da + db
                break
            fb = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & rb
            if not fb:
                break
            db += 1
            rb ^= fb
            vb |= fb
            if fb & va:
                ans = da + db
                break
            if da == 48 or da == 128 or da == 256:
                # Corridor-like maze (serpentine / perfect): the frontier
                # stays tiny for thousands of layers, so a flat cell BFS
                # over the unvisited remainder beats more bitset layers.
                # Open/room/random mazes visit far more cells by now and
                # never switch; the density guard keeps a corridor that
                # opens into rooms on the bitset path.
                if (va.bit_count() + vb.bit_count() < 5 * da
                        and grid.count(b"#") * 3 > r * c):
                    pad = ((size + 7) // 8) * 8 - size
                    g = bytearray(b"\x01" * w)
                    g += b"".join(map(_EXP.__getitem__,
                                      ra.to_bytes((size + 7) // 8, "big"))
                                  )[pad:pad + size]
                    g += b"\x01" * w
                    e = grid.find(b"E") + w
                    front = []
                    f = fa
                    while f:
                        lsb = f & -f
                        front.append(size - lsb.bit_length() + w)
                        f ^= lsb
                    dist = da
                    while front:
                        nxt = []
                        ap = nxt.append
                        for cur in front:
                            n = cur + 1
                            if not g[n]:
                                g[n] = 1
                                ap(n)
                            n = cur - 1
                            if not g[n]:
                                g[n] = 1
                                ap(n)
                            n = cur + w
                            if not g[n]:
                                g[n] = 1
                                ap(n)
                            n = cur - w
                            if not g[n]:
                                g[n] = 1
                                ap(n)
                        dist += 1
                        if e in nxt:
                            ans = dist
                            front = []
                            break
                        front = nxt
                    break
        append(str(ans))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()

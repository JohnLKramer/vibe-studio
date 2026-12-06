"""Report glyphs whose contours cross themselves or each other, from the compiled TTF.

Usage: uv run --no-project --isolated --with fonttools python -I tools/self_intersect.py <font.ttf>
Flattens every quadratic curve into 16 line pieces and tests every pair of
non-adjacent pieces for a proper crossing. Exits 1 if any glyph has one.
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen


def flatten(glyphset, name):
    pen = DecomposingRecordingPen(glyphset)
    glyphset[name].draw(pen)
    contours, cur, start = [], [], None
    for op, args in pen.value:
        if op == "moveTo":
            cur = [args[0]]
        elif op == "lineTo":
            cur.append(args[0])
        elif op == "qCurveTo":
            pts = list(args)
            p0 = cur[-1]
            offs, end = pts[:-1], pts[-1]
            segs = []
            for i, c in enumerate(offs):
                e = end if i == len(offs) - 1 else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
                segs.append((c, e))
            for c, e in segs:
                for k in range(1, 17):
                    t = k / 16
                    cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * e[0],
                                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * e[1]))
                p0 = e
        elif op in ("closePath", "endPath"):
            contours.append(cur)
    return contours


def cross(a, b, c, d):
    def o(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def main():
    font = TTFont(sys.argv[1])
    gs = font.getGlyphSet()
    bad = []
    for name in font.getGlyphOrder():
        segs = []
        for ci, c in enumerate(flatten(gs, name)):
            n = len(c)
            segs += [(ci, i, n, c[i], c[(i + 1) % n]) for i in range(n)]
        hits = 0
        for i in range(len(segs)):
            for j in range(i + 1, len(segs)):
                ci, ii, n, a, b = segs[i]
                cj, jj, _, c, d = segs[j]
                if ci == cj and (abs(ii - jj) <= 1 or abs(ii - jj) == n - 1):
                    continue
                if cross(a, b, c, d):
                    hits += 1
        if hits:
            bad.append(f"{name}: {hits} crossings")
    print("\n".join(bad) if bad else f"no crossings in {len(font.getGlyphOrder())} glyphs")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

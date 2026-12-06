# Measures stroke widths from the compiled TTF (R10): horizontal ray of sun,
# vertical snowflake arm, fog bar, umbrella shaft, via control-free on-curve point spans.
import sys
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1]); gs = f.getGlyphSet(); glyf = f["glyf"]
def pts(n):
    g = glyf[n]; c, e, fl = g.getCoordinates(glyf); return c, e, fl
def straight_spans(n, axis):
    c, ends, fl = pts(n); out = set(); s = 0
    for e in ends:
        on = [c[i] for i in range(s, e + 1) if fl[i] & 1]
        for i in range(len(on)):
            a, b = on[i], on[(i + 1) % len(on)]
            # pairs of on-curve points on a straight edge parallel to the stroke: width = distance between parallel edges
        s = e + 1
    return out
from fontTools.pens.recordingPen import DecomposingRecordingPen
for name, axis in [("sun", "h"), ("fog", "h"), ("snowflake", "v"), ("umbrella", "v")]:
    c, ends, fl = pts(name); s = 0; widths = []
    for e in ends:
        on = [tuple(c[i]) for i in range(s, e + 1) if fl[i] & 1]
        if axis == "h":
            ys = sorted({y for x, y in on}); 
            # straight horizontal edges: consecutive on-curve points with equal y
            edges = [on[i][1] for i in range(len(on)) if on[i][1] == on[(i+1) % len(on)][1] and on[i][0] != on[(i+1) % len(on)][0]]
        else:
            edges = [on[i][0] for i in range(len(on)) if on[i][0] == on[(i+1) % len(on)][0] and on[i][1] != on[(i+1) % len(on)][1]]
        edges = sorted(set(edges))
        if len(edges) >= 2:
            widths.append(edges[-1] - edges[0] if len(edges) == 2 else [b - a for a, b in zip(edges, edges[1:])])
        s = e + 1
    print(name, axis, widths)

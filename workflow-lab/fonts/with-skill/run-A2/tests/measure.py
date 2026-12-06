"""Measure stem widths (R11) and the stress angle of o (R10) from the compiled TTFs."""
import json, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import BasePen
import numpy as np

def contours(font, name):
    gs = font.getGlyphSet()
    pts_all = []
    class P(BasePen):
        def __init__(s): super().__init__(gs); s.c=[]; s.cur=None
        def _moveTo(s,p): s.cur=[p]
        def _lineTo(s,p): s.cur.append(p)
        def _qCurveToOne(s,a,b):
            p0=s.cur[-1]
            for t in np.linspace(0,1,12)[1:]:
                s.cur.append(((1-t)**2*p0[0]+2*(1-t)*t*a[0]+t*t*b[0], (1-t)**2*p0[1]+2*(1-t)*t*a[1]+t*t*b[1]))
        def _closePath(s): s.c.append(s.cur); s.cur=None
    p=P(); gs[name].draw(p); return p.c

def ink_width(cs, y):
    xs=[]
    for c in cs:
        for (x0,y0),(x1,y1) in zip(c, c[1:]+c[:1]):
            if (y0<=y<y1) or (y1<=y<y0):
                xs.append(x0+(y-y0)*(x1-x0)/(y1-y0))
    xs.sort(); return [round(b-a,1) for a,b in zip(xs[0::2], xs[1::2])]

out={}
for style in ["Regular","Italic"]:
    f=TTFont(f"Halverd-{style}.ttf")
    r={}
    if style=="Regular":
        r["l_width_at_234"]=ink_width(contours(f,"l"),234)
        r["I_width_at_335"]=ink_width(contours(f,"I"),335)
    cs=contours(f,"o")
    tops=[]
    for c in cs:
        a=np.array(c); i=a[:,1].argmax(); tops.append((round(a[i,0],1), round(a[i,1],1)))
    r["o_contour_tops"]=tops
    r["o_top_x_offset"]=round(abs(tops[0][0]-tops[1][0]),1)
    out[style]=r
print(json.dumps(out, indent=1))

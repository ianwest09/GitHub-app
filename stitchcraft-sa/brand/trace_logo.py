"""Trace the supplied StitchCraft logo JPG into clean SVG vectors (full logo, needle mark, wordmark)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
import potrace

HERE = Path(__file__).resolve().parent
SRC = HERE / "stitchcraft-logo-original.jpg"
SCALE = 3

img = Image.open(SRC).convert("L")
big = img.resize((img.width * SCALE, img.height * SCALE), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
arr = np.array(big)
bw = arr < 150  # True = ink

def trace(mask, x0, y0, x1, y1, name, fill="#000000"):
    sub = mask[y0:y1, x0:x1]
    bmp = potrace.Bitmap(~sub)  # potracer treats False as ink
    path = bmp.trace(turdsize=12, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY, alphamax=1.0, opticurve=True, opttolerance=0.2)
    parts = []
    for curve in path:
        sp = curve.start_point
        d = [f"M{sp.x:.2f},{sp.y:.2f}"]
        for seg in curve.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x:.2f},{seg.c.y:.2f}L{seg.end_point.x:.2f},{seg.end_point.y:.2f}")
            else:
                d.append(f"C{seg.c1.x:.2f},{seg.c1.y:.2f} {seg.c2.x:.2f},{seg.c2.y:.2f} {seg.end_point.x:.2f},{seg.end_point.y:.2f}")
        d.append("Z")
        parts.append("".join(d))
    w, h = x1 - x0, y1 - y0
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="StitchCraft">'
           f'<path fill="{fill}" fill-rule="evenodd" d="{" ".join(parts)}"/></svg>')
    (HERE / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(name, w, h, len(parts), "curves")

ys, xs = np.where(bw)
pad = 18
X0, Y0, X1, Y1 = xs.min() - pad, ys.min() - pad, xs.max() + pad, ys.max() + pad
# Gap between needle/thread (ends ~row 478 in source) and wordmark (starts ~row 518)
split = 498 * SCALE
trace(bw, X0, Y0, X1, Y1, "stitchcraft-logo")
needle = bw[:split]; nys, nxs = np.where(needle)
trace(bw, nxs.min() - pad, nys.min() - pad, nxs.max() + pad, split, "stitchcraft-mark")
word = bw[split:]; wys, wxs = np.where(word)
trace(bw, wxs.min() - pad, split + wys.min() - pad, wxs.max() + pad, split + wys.max() + pad, "stitchcraft-wordmark")

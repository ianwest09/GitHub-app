"""Build web/PDF brand assets from the traced StitchCraft SVGs."""
import re
from pathlib import Path
import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
WEB = HERE.parent / "website" / "assets" / "brand"
WEB.mkdir(parents=True, exist_ok=True)
import reportlab
VERA = Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"

def svg_text(name):
    return (HERE / f"{name}.svg").read_text(encoding="utf-8")

def render(svg: str, width_px: int) -> Image.Image:
    doc = pymupdf.open(stream=svg.encode(), filetype="svg")
    page = doc[0]
    z = width_px / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True)
    return Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)

logo = svg_text("stitchcraft-logo")
mark = svg_text("stitchcraft-mark")

# 1. SVG logos for the website (black + white)
(WEB / "stitchcraft-logo.svg").write_text(logo.replace('fill="#000000"', 'fill="#18222c"'), encoding="utf-8")
(WEB / "stitchcraft-logo-white.svg").write_text(logo.replace('fill="#000000"', 'fill="#ffffff"'), encoding="utf-8")

# 2. Needle-only icon (crop the mark's viewBox to exclude the dashed stitch line)
vb_w, vb_h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', mark).groups())
x0 = vb_w * 0.345  # keep the full last stitch dash
side = max(vb_w - x0, vb_h)
pad = side * 0.06
cx, cy = x0 + (vb_w - x0) / 2, vb_h / 2
vb = f"{cx - side/2 - pad:.1f} {cy - side/2 - pad:.1f} {side + 2*pad:.1f} {side + 2*pad:.1f}"
needle = re.sub(r'viewBox="[^"]+" width="[^"]+" height="[^"]+"', f'viewBox="{vb}" width="512" height="512"', mark)
needle = needle.replace('fill="#000000"', 'fill="#18222c"')
(WEB / "stitchcraft-needle.svg").write_text(needle, encoding="utf-8")

# Favicon SVG: needle on a linen rounded square (stays visible on dark browser tabs)
inner = re.search(r"(<path .*?/>)", needle).group(1)
s = side + 2 * pad
fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="64" height="64">'
       f'<rect x="{cx - s/2:.1f}" y="{cy - s/2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{s*0.2:.1f}" fill="#f7f4ee"/>'
       f'{inner}</svg>')
# Small-size version: add a stroke so the fine thread stays visible at 16-32px
fav_bold = fav.replace('fill-rule="evenodd"', f'fill-rule="evenodd" stroke="#18222c" stroke-width="{s*0.022:.1f}" stroke-linejoin="round"')
(WEB / "favicon.svg").write_text(fav_bold, encoding="utf-8")

# 3. PNG icons
for size, name in [(32, "favicon-32.png"), (180, "apple-touch-icon.png"), (512, "icon-512.png")]:
    src = fav_bold if size <= 64 else fav.replace('fill-rule="evenodd"', f'fill-rule="evenodd" stroke="#18222c" stroke-width="{s*0.006:.1f}"')
    im = render(src, size * 2).resize((size, size), Image.LANCZOS)
    im.save(WEB / name)

# 4. Transparent PNG logos (for PDFs / WhatsApp / print)
render(logo, 1400).save(HERE / "stitchcraft-logo-black.png")
render(logo.replace('fill="#000000"', 'fill="#ffffff"'), 1400).save(HERE / "stitchcraft-logo-white.png")
# WhatsApp / Facebook profile picture: centred logo on white square
sq = Image.new("RGB", (1080, 1080), "white")
lg = render(logo, 760)
sq.paste(lg, ((1080 - lg.width) // 2, (1080 - lg.height) // 2), lg)
sq.save(HERE / "stitchcraft-profile-1080.png")

# 5. Open Graph link-preview image 1200x630
og = Image.new("RGB", (1200, 630), (247, 244, 238))
d = ImageDraw.Draw(og)
d.rectangle([0, 0, 1200, 10], fill=(27, 42, 56))
lg = render(logo, 420)
og.paste(lg, (90, (630 - lg.height) // 2), lg)
d.line([(585, 150), (585, 480)], fill=(199, 188, 169), width=2)
f_big = ImageFont.truetype(str(VERA), 40)
f_mid = ImageFont.truetype(str(VERA), 27)
f_sm = ImageFont.truetype(str(VERA), 23)
y = 175
for line in ["Custom curtains,", "Roman blinds &", "soft furnishings"]:
    d.text((630, y), line, font=f_big, fill=(24, 34, 44)); y += 54
y += 26
d.text((630, y), "Bredasdorp & the Overberg", font=f_mid, fill=(58, 90, 68)); y += 46
d.text((630, y), "WhatsApp Ian: 067 296 5711", font=f_sm, fill=(79, 93, 107))
og.save(WEB / "og-image.png", optimize=True)
print("brand assets built:", sorted(p.name for p in WEB.iterdir()))

# 6. Compact print logo for PDFs (grayscale + alpha, ~300 dpi at 60 mm wide)
pr = render(logo, 700).convert("LA")
pr.save(HERE / "stitchcraft-logo-print.png", optimize=True)
print("print logo:", (HERE / "stitchcraft-logo-print.png").stat().st_size, "bytes")

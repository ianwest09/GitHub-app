#!/usr/bin/env python3
"""Export every page of a scanned PDF as a JPEG in pages/page-NNN.jpg.

Pages that are a single full-page embedded JPEG (the usual case for scanned
PDFs) are extracted byte-for-byte — the true source scan, no re-compression.
Any other page is rendered with PyMuPDF at 2x as JPEG q90.

Optionally link the images into an OCR markdown produced by ocr_pdf.py:
each '<!-- page N -->' marker gets a '![](pages/page-NNN.jpg)' preview above
its text.

Usage:
  python export_page_images.py INPUT.pdf -o pages/
  python export_page_images.py INPUT.pdf -o pages/ --link-into output.md
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pymupdf


def full_page_jpeg(page: pymupdf.Page) -> bytes | None:
    """Return embedded JPEG bytes if this page is exactly one full-page image."""
    imgs = page.get_images(full=True)
    if len(imgs) != 1:
        return None
    xref = imgs[0][0]
    rects = page.get_image_rects(xref)
    if len(rects) != 1:
        return None
    r, pr = rects[0], page.rect
    # image must cover ~the whole page (allow 2% slack)
    covers = (abs(r.x0 - pr.x0) < pr.width * 0.02 and abs(r.y0 - pr.y0) < pr.height * 0.02
              and abs(r.x1 - pr.x1) < pr.width * 0.02 and abs(r.y1 - pr.y1) < pr.height * 0.02)
    if not covers:
        return None
    info = page.parent.extract_image(xref)
    return info["image"] if info["ext"] in ("jpeg", "jpg") else None


def link_into(md_path: Path, names: list[str]) -> int:
    """Insert image previews under each '<!-- page N -->' marker (idempotent)."""
    text = md_path.read_text(encoding="utf-8")
    inserted = 0

    def repl(m: re.Match) -> str:
        nonlocal inserted
        n = int(m.group(1)) - 1
        if not 0 <= n < len(names):
            return m.group(0)
        if f"({names[n]})" in text:  # already linked (cheap global check)
            return m.group(0)
        inserted += 1
        return f"{m.group(0)}\n\n![page {n + 1}]({names[n]})"

    new = re.sub(r"<!-- page (\d+) -->", repl, text)
    md_path.write_text(new, encoding="utf-8")
    return inserted


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("-o", "--outdir", type=Path, default=Path("pages"),
                    help="Output directory for page-NNN.jpg (default: pages/)")
    ap.add_argument("--link-into", type=Path, default=None,
                    help="OCR markdown to embed image previews into")
    args = ap.parse_args()

    if not args.pdf.is_file():
        ap.error(f"no such file: {args.pdf}")
    args.outdir.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(args.pdf)
    pad = max(3, len(str(doc.page_count)))
    names: list[str] = []
    extracted = rendered = 0
    for pno, page in enumerate(doc, 1):
        name = f"pages/page-{pno:0{pad}d}.jpg"
        out = args.outdir / Path(name).name
        data = full_page_jpeg(page)
        if data is not None:
            out.write_bytes(data)
            extracted += 1
        else:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
            pix.save(out, jpg_quality=90)
            rendered += 1
        names.append(name)
        if pno % 50 == 0 or pno == doc.page_count:
            print(f"[img] {pno}/{doc.page_count} pages written", flush=True)

    total = sum(f.stat().st_size for f in args.outdir.glob("page-*.jpg"))
    print(f"[img] done: {extracted} extracted (original JPEGs), {rendered} rendered, "
          f"{total / 1e6:.1f} MB total in {args.outdir}", flush=True)

    if args.link_into:
        n = link_into(args.link_into, names)
        print(f"[img] linked {n} previews into {args.link_into}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

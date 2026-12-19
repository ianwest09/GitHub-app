#!/usr/bin/env python3
"""Create a searchable PDF from a scanned/image PDF.

Runs RapidOCR on each page and writes the recognized text as an INVISIBLE
text layer (render mode 3) on top of the original page images: the output
PDF looks identical to the original but can be searched, selected and copied.

Pages are processed independently, so --pages can split the work across
parallel processes writing partial PDFs that are then merged (see README).

Usage:
  python make_searchable_pdf.py INPUT.pdf -o output.pdf
  python make_searchable_pdf.py INPUT.pdf -o part1.pdf --pages 1-73
"""

from __future__ import annotations

import argparse
import math
import re
import sys
import time
from pathlib import Path

import pymupdf
from rapidocr_onnxruntime import RapidOCR


def parse_pages(spec: str | None, page_count: int) -> list[int]:
    """Parse '3', '2-10', '5,8,12-15' into a sorted list of 0-based page numbers."""
    if not spec:
        return list(range(page_count))
    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            raise ValueError(f"Bad --pages spec: {part!r}")
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        for p in range(a, b + 1):
            if not 1 <= p <= page_count:
                raise ValueError(f"Page {p} out of range 1-{page_count}")
            pages.add(p - 1)
    return sorted(pages)


def quad_placement(box: list[list[float]], scale: float) -> tuple[tuple[float, float], float]:
    """Convert an OCR quad (image pixels) to (baseline-start, height) in page points."""
    pts = [(x / scale, y / scale) for x, y in box]
    pts.sort(key=lambda p: (p[1], p[0]))          # top-to-bottom
    top, bottom = pts[:2], pts[2:]
    tl = min(top, key=lambda p: p[0])             # top-left
    bl = min(bottom, key=lambda p: p[0])          # bottom-left
    h = math.dist(tl, bl) or 8.0
    return bl, h


def cp1252(text: str) -> str:
    """Helvetica/WinAnsi-safe text (invisible layer; only needs to be searchable)."""
    return text.encode("cp1252", "replace").decode("cp1252")


def set_pdf_metadata(doc: pymupdf.Document, args: argparse.Namespace) -> None:
    """Set useful document metadata and a navigation outline."""
    metadata = doc.metadata or {}
    metadata.update({
        "title": args.title,
        "author": args.author,
        "subject": args.subject,
        "keywords": args.keywords,
        "creator": "GitHub Copilot / RapidOCR",
    })
    doc.set_metadata(metadata)

    if args.outline:
        doc.set_toc([
            [1, "Introduction", 7],
            [1, "The Branding Direction", 16],
            [1, "Product Development", 38],
            [1, "Wholesaling", 82],
            [1, "Marketing", 98],
            [1, "Retailing", 132],
            [1, "Starting Your Brand", 170],
            [1, "Form Section", 196],
            [1, "Reference", 212],
        ])

    try:
        doc.xref_set_key(doc.pdf_catalog(), "Lang", f"({args.language})")
    except AttributeError:
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path, help="Input scanned/image PDF")
    ap.add_argument("-o", "--output", type=Path, required=True, help="Output PDF")
    ap.add_argument("--scale", type=float, default=2.5,
                    help="OCR render zoom factor (default 2.5)")
    ap.add_argument("--pages", default=None,
                    help="Pages to process, e.g. '1-73' (default: all)")
    ap.add_argument("--title", default="The Fashion Business Manual",
                    help="PDF document title")
    ap.add_argument("--author", default="Fashionary",
                    help="PDF document author")
    ap.add_argument("--subject",
                    default="An illustrated guide to building a fashion brand",
                    help="PDF document subject")
    ap.add_argument("--keywords",
                    default="fashion, branding, production, wholesaling, marketing, retailing, business",
                    help="Comma-separated PDF keywords")
    ap.add_argument("--language", default="en-US",
                    help="PDF document language")
    ap.add_argument("--outline", action=argparse.BooleanOptionalAction, default=True,
                    help="Add navigation bookmarks (default: enabled)")
    args = ap.parse_args()

    if not args.pdf.is_file():
        ap.error(f"no such file: {args.pdf}")

    doc = pymupdf.open(args.pdf)
    pages = parse_pages(args.pages, doc.page_count)
    print(f"[searchable] {args.pdf.name}: {doc.page_count} pages, "
          f"processing {len(pages)} at scale x{args.scale}", flush=True)

    engine = RapidOCR()
    t0 = time.time()
    lines_done = 0
    for i, pno in enumerate(pages, 1):
        page = doc[pno]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(args.scale, args.scale))
        result, _ = engine(pix.tobytes("png"))
        for item in result or []:
            box, text, _score = item
            text = cp1252(text.strip())
            if not text:
                continue
            bl, h = quad_placement(box, args.scale)
            fontsize = max(4.0, min(72.0, 0.85 * h))
            try:
                # render_mode=3 -> invisible text: searchable but not drawn
                page.insert_text((bl[0], bl[1] - 0.12 * h), text,
                                 fontsize=fontsize, fontname="helv",
                                 render_mode=3, overlay=True)
                lines_done += 1
            except Exception as e:  # never lose a page over one bad line
                print(f"[searchable]   skip line on page {pno + 1}: {e}", flush=True)
        if i % 10 == 0 or i == len(pages):
            dt = time.time() - t0
            print(f"[searchable] {i}/{len(pages)} pages  lines={lines_done}  "
                  f"elapsed={dt:.0f}s", flush=True)

    set_pdf_metadata(doc, args)
    doc.save(args.output, garbage=3, deflate=True)
    print(f"[searchable] done in {time.time() - t0:.0f}s -> {args.output} "
          f"({args.output.stat().st_size / 1e6:.1f} MB, {lines_done} text lines)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

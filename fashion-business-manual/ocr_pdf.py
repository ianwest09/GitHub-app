#!/usr/bin/env python3
"""OCR an image-based (scanned) PDF into Markdown/text.

Stack:
  * PyMuPDF (pymupdf)          -> renders each PDF page to a PNG image
  * RapidOCR (onnxruntime)     -> PaddleOCR models via ONNX, CPU-only, pip-only

Usage:
  python ocr_pdf.py INPUT.pdf -o output.md
  python ocr_pdf.py INPUT.pdf -o output.md --pages 1-5   # quick test
  python ocr_pdf.py INPUT.pdf -o output.md --scale 3     # higher render DPI
"""

from __future__ import annotations

import argparse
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


def ocr_page(engine: RapidOCR, page: pymupdf.Page, scale: float) -> list[str]:
    """Render one page and return its recognized lines in reading order."""
    pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale))
    result, _ = engine(pix.tobytes("png"))
    if not result:
        return []
    # RapidOCR returns [box, text, score] per line; boxes are already in
    # row-major reading order from PaddleOCR's box sorter.
    return [text for _box, text, _score in result if text.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path, help="Input PDF (image/scanned)")
    ap.add_argument("-o", "--output", type=Path, default=None,
                    help="Output Markdown path (default: <pdf-stem>_OCR.md)")
    ap.add_argument("--scale", type=float, default=2.5,
                    help="Render zoom factor; 2.5 ≈ 180 DPI (default 2.5)")
    ap.add_argument("--pages", default=None,
                    help="Pages to process, e.g. '1-5' or '2,7,10-12' (default: all)")
    args = ap.parse_args()

    if not args.pdf.is_file():
        ap.error(f"no such file: {args.pdf}")
    out = args.output or args.pdf.with_name(args.pdf.stem + "_OCR.md")

    doc = pymupdf.open(args.pdf)
    pages = parse_pages(args.pages, doc.page_count)
    print(f"[ocr] {args.pdf.name}: {doc.page_count} pages, "
          f"processing {len(pages)} at scale x{args.scale}", flush=True)

    engine = RapidOCR()
    chunks: list[str] = []
    t0 = time.time()
    for i, pno in enumerate(pages, 1):
        lines = ocr_page(engine, doc[pno], args.scale)
        body = "\n".join(lines)
        chunks.append(f"<!-- page {pno + 1} -->\n\n{body}\n" if body
                      else f"<!-- page {pno + 1} -->\n\n*(no text detected)*\n")
        dt = time.time() - t0
        print(f"[ocr] page {pno + 1:>4}/{doc.page_count}  "
              f"lines={len(lines):>3}  elapsed={dt:.0f}s", flush=True)

    header = (f"<!-- OCR of {args.pdf.name} — "
              f"{len(pages)} pages via RapidOCR (PaddleOCR/ONNX), scale x{args.scale} -->\n\n")
    out.write_text(header + "\n---\n\n".join(chunks), encoding="utf-8")
    total = time.time() - t0
    print(f"[ocr] done in {total:.0f}s -> {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

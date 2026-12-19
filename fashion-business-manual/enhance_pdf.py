#!/usr/bin/env python3
"""Add document metadata, language, and navigation to a searchable PDF."""

from __future__ import annotations

import argparse
from pathlib import Path

import pymupdf


OUTLINE = [
    [1, "Introduction", 7],
    [1, "The Branding Direction", 16],
    [1, "Product Development", 38],
    [1, "Wholesaling", 82],
    [1, "Marketing", 98],
    [1, "Retailing", 132],
    [1, "Starting Your Brand", 170],
    [1, "Form Section", 196],
    [1, "Reference", 212],
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("-o", "--output", type=Path, default=None)
    ap.add_argument("--language", default="en-US")
    args = ap.parse_args()

    if not args.pdf.is_file():
        ap.error(f"no such file: {args.pdf}")

    output = args.output or args.pdf
    temp = output.with_name(output.stem + ".tmp.pdf")
    doc = pymupdf.open(args.pdf)

    metadata = doc.metadata or {}
    metadata.update({
        "title": "The Fashion Business Manual",
        "author": "Fashionary",
        "subject": "An illustrated guide to building a fashion brand",
        "keywords": "fashion, branding, production, wholesaling, marketing, retailing, business",
        "creator": "GitHub Copilot / RapidOCR",
    })
    doc.set_metadata(metadata)
    doc.set_toc(OUTLINE)

    try:
        doc.xref_set_key(doc.pdf_catalog(), "Lang", f"({args.language})")
    except AttributeError:
        pass

    doc.save(temp, garbage=4, deflate=True)
    doc.close()
    temp.replace(output)

    check = pymupdf.open(output)
    text_pages = sum(bool(check[p].get_text().strip()) for p in range(check.page_count))
    metadata = check.metadata
    print(
        f"[enhance] {output}: {check.page_count} pages, "
        f"{text_pages} pages with text, {len(check.get_toc())} bookmarks"
    )
    print(f"[enhance] title={metadata.get('title')!r}; author={metadata.get('author')!r}")
    check.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Fashion Business Manual — OCR extraction

OCR of `Fashion_Business_Manual_under_10MB-1.pdf` (FASHIONARY, *The Fashion Business
Manual — An Illustrated Guide to Building a Fashion Brand*, 218 pages).
The PDF contains **no text layer** — every page is a single embedded scan image
(564×859 px, ~60 DPI native), so the text was recovered with OCR.

## Result

* `Fashion_Business_Manual_OCR.pdf` — **the new PDF**: visually identical to the
  original, but every page carries an invisible OCR text layer, so it can be
  searched, selected and copied. (Built by `make_searchable_pdf.py`.)
* `Fashion_Business_Manual_OCR.md` — the full extracted text, one section per PDF
  page (marked with `<!-- page N -->`), with the page's scan embedded above its
  text: image and OCR side by side.
* `pages/page-001.jpg … page-218.jpg` — every page as an image (8.8 MB total).
  217 pages are the **original embedded scan JPEGs, extracted byte-for-byte**
  (no quality loss); page 217 (a full-bleed page) is a 2× PyMuPDF render.

## OCR stack

| Component | Why |
|---|---|
| **[RapidOCR](https://github.com/RapidAI/RapidOCR) (`rapidocr-onnxruntime`)** | PaddleOCR models running on ONNX Runtime — pip-only, CPU-only, no system packages needed (this sandbox has no apt access to install Tesseract). Strong multilingual text detection + recognition. |
| **PyMuPDF (`pymupdf`)** | Renders each PDF page to PNG at the OCR scale. |
| **`opencv-python-headless`** | RapidOCR's OpenCV dependency, GUI-free build (works without `libGL`). |

Alternatives considered: **Tesseract** (best-known OCR, but needs system packages
we can't install here), **EasyOCR / PaddleOCR / Surya** (need PyTorch or
PaddlePaddle — gigabytes of deps), **ocrmypdf** (wraps Tesseract).

## Reproduce

```bash
python3 -m venv .venv
.venv/bin/pip install -r fashion-business-manual/requirements.txt
.venv/bin/python fashion-business-manual/ocr_pdf.py INPUT.pdf -o output.md
```

Useful flags:

* `--pages 1-5` — OCR a page range only (good for quick tests)
* `--scale 2.5` — render zoom (default 2.5 ≈ 3× the native scan resolution)

## Known limits

The source scans are only ~60 DPI, so very small print (e.g. the copyright page)
comes out imperfectly — the pixel data simply isn't in the file. Body text,
headings and captions extract cleanly.

## Page images

```bash
.venv/bin/python fashion-business-manual/export_page_images.py INPUT.pdf \
    -o fashion-business-manual/pages \
    --link-into fashion-business-manual/Fashion_Business_Manual_OCR.md
```

`--link-into` (optional) embeds a `![page N](pages/page-NNN.jpg)` preview under
each `<!-- page N -->` marker in the OCR markdown (idempotent — safe to re-run).

## PDF metadata and navigation

```bash
.venv/bin/python fashion-business-manual/enhance_pdf.py \
  fashion-business-manual/Fashion_Business_Manual_OCR.pdf
```

This adds the document title, author, subject, keywords, an `en-US` language
catalog entry, and bookmarks for the manual's main sections.

## Searchable PDF

```bash
.venv/bin/python fashion-business-manual/make_searchable_pdf.py INPUT.pdf \
    -o output.pdf
```

Runs the same OCR and writes each recognized line into the PDF as an invisible
text layer (PDF render mode 3) positioned over the scan. `--pages 1-73` splits
the work across parallel processes that write partial PDFs, which can then be
merged with `pymupdf.open(a); doc.insert_pdf(b)`.

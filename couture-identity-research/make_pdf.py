"""Build the printed editorial PDF from HAUTE-COUTURE-IDENTITY-REPORT.md.

Minimal markdown-subset renderer using reportlab built-in fonts:
# / ## / ### / #### headings, - bullets, 1. numbered, | tables |,
*italic* paragraphs, **bold**, [text](url) links, and --- rules.
"""
import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
)

HERE = Path(__file__).parent
SRC = HERE / "HAUTE-COUTURE-IDENTITY-REPORT.md"
OUT = HERE / "Global-Haute-Couture-Identity-Research-Ian-West-Couture.pdf"

INK = colors.HexColor("#1d1a15")
GOLD = colors.HexColor("#9a7b3f")
MUTED = colors.HexColor("#6e665b")
LINE = colors.HexColor("#e3dcc9")
TBL_HEAD = colors.HexColor("#3a342a")
TBL_ROW = colors.HexColor("#f5f1e8")

PAGE_W, PAGE_H = A4
MARGIN = 18 * mm
AVAIL = PAGE_W - 2 * MARGIN

S = {
    "h1": ParagraphStyle("h1", fontName="Times-Bold", fontSize=26, leading=32,
                         textColor=INK, alignment=TA_CENTER, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Times-Bold", fontSize=16.5, leading=21,
                         textColor=INK, spaceBefore=14, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName="Times-Bold", fontSize=13, leading=17,
                         textColor=GOLD, spaceBefore=11, spaceAfter=3),
    "h4": ParagraphStyle("h4", fontName="Times-BoldItalic", fontSize=11, leading=15,
                         textColor=INK, spaceBefore=8, spaceAfter=3),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=14,
                           textColor=INK, alignment=TA_JUSTIFY, spaceAfter=5),
    "italic": ParagraphStyle("italic", fontName="Times-Italic", fontSize=10.5, leading=15,
                             textColor=MUTED, alignment=TA_LEFT, spaceAfter=8),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=9.5, leading=13.5,
                             textColor=INK, leftIndent=14, bulletIndent=3, spaceAfter=3),
    "number": ParagraphStyle("number", fontName="Helvetica", fontSize=9.5, leading=13.5,
                             textColor=INK, leftIndent=16, bulletIndent=3, spaceAfter=3),
    "th": ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8.5, leading=11,
                         textColor=colors.white),
    "td": ParagraphStyle("td", fontName="Helvetica", fontSize=8.5, leading=11.5,
                         textColor=INK),
}


def inline(text: str) -> str:
    """Escape HTML, then restore the small set of markup we use."""
    t = html.escape(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", r'<font color="#9a7b3f" size="8">\1</font> '
               r'<font color="#8a7a5e" size="7.5">(\2)</font>', t)
    return t


def parse_table(lines):
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells):
            continue
        rows.append(cells)
    return rows


def build_story():
    story = []
    lines = SRC.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        stripped = ln.strip()
        if not stripped or stripped == "---":
            i += 1
            continue
        if stripped.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            rows = parse_table(block)
            if rows:
                data = [[Paragraph(inline(c), S["th"]) for c in rows[0]]]
                for r in rows[1:]:
                    data.append([Paragraph(inline(c), S["td"]) for c in r])
                ncols = max(len(r) for r in rows)
                tbl = Table(data, colWidths=[AVAIL / ncols] * ncols, hAlign="LEFT")
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), TBL_HEAD),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TBL_ROW]),
                    ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(Spacer(1, 4))
                story.append(tbl)
                story.append(Spacer(1, 6))
            continue
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            story.append(Paragraph(inline(stripped[level:].strip()), S["h%d" % min(level, 4)]))
            i += 1
            continue
        if stripped.startswith("- "):
            story.append(Paragraph(inline(stripped[2:]), S["bullet"], bulletText="\u2022"))
            i += 1
            continue
        if re.match(r"^\d+\.\s", stripped):
            m = re.match(r"^(\d+)\.\s(.*)$", stripped)
            story.append(Paragraph(inline(m.group(2)), S["number"],
                                   bulletText=m.group(1) + "."))
            i += 1
            continue
        if stripped.startswith("*") and stripped.endswith("*") and not stripped.startswith("**"):
            story.append(Paragraph(inline(stripped.strip("*")), S["italic"]))
            i += 1
            continue
        story.append(Paragraph(inline(stripped), S["body"]))
        i += 1
    return story


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, 14 * mm, PAGE_W - MARGIN, 14 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GOLD)
    canvas.drawString(MARGIN, 9.5 * mm, "Global Haute Couture Identity Research  \u00b7  Ian West Couture")
    canvas.drawRightString(PAGE_W - MARGIN, 9.5 * mm, str(canvas.getPageNumber()))
    canvas.restoreState()


def main():
    doc = BaseDocTemplate(str(OUT), pagesize=A4,
                          leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=16 * mm, bottomMargin=18 * mm,
                          title="Global Haute Couture Identity Research for Ian West Couture",
                          author="Ian West Couture")
    frame = Frame(MARGIN, 18 * mm, AVAIL, PAGE_H - 34 * mm, id="main")
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=on_page)])
    doc.build(build_story())
    print("wrote", OUT)


if __name__ == "__main__":
    main()

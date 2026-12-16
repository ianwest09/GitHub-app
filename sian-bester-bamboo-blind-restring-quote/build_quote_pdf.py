#!/usr/bin/env python3
"""Build the A4 client-facing provisional quotation PDF for Q-2026-PA02.

Run with the workspace venv:
    .venv/bin/python sian-bester-bamboo-blind-restring-quote/build_quote_pdf.py

The source text also lives in Client_Quote_Q-2026-PA02_DRAFT.md.
"""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = Path(__file__).resolve().parent
OUT = OUT_DIR / "Client_Quote_Q-2026-PA02_DRAFT.pdf"
LOGO = ROOT / "stitchcraft-sa" / "brand" / "stitchcraft-logo-black.png"

SLATE = colors.HexColor("#1E3A4C")
OCHRE = colors.HexColor("#B86B35")
CREAM = colors.HexColor("#F8F6F1")
GREEN = colors.HexColor("#1E8449")
BORDER = colors.HexColor("#CBD5E1")
INK = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#64748B")
LIGHT = colors.HexColor("#F1F5F9")
GREEN_TINT = colors.HexColor("#E8F5E9")

PAGE_W, PAGE_H = A4
LM = RM = 18 * mm
TM = 16 * mm
BM = 20 * mm
CONTENT_W = PAGE_W - LM - RM


def styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "brand": ParagraphStyle(
            "brand", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=15, leading=17, textColor=SLATE, spaceAfter=1,
        ),
        "brand_sub": ParagraphStyle(
            "brand_sub", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.5, leading=9, textColor=MUTED,
        ),
        "meta": ParagraphStyle(
            "meta", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.5, leading=12, textColor=SLATE, alignment=TA_RIGHT,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=11.5, leading=14, textColor=SLATE, spaceBefore=7, spaceAfter=4,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=9.5, leading=12, textColor=SLATE, spaceBefore=6, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=10.5, textColor=INK, alignment=TA_LEFT,
        ),
        "small": ParagraphStyle(
            "small", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.5, leading=10, textColor=INK, alignment=TA_LEFT,
        ),
        "tiny": ParagraphStyle(
            "tiny", parent=base["Normal"], fontName="Helvetica",
            fontSize=6.8, leading=8.8, textColor=MUTED, alignment=TA_LEFT,
        ),
        "label": ParagraphStyle(
            "label", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=7.8, leading=10, textColor=SLATE, alignment=TA_LEFT,
        ),
        "th": ParagraphStyle(
            "th", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=7.5, leading=9.5, textColor=colors.white, alignment=TA_LEFT,
        ),
        "price": ParagraphStyle(
            "price", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8, leading=10.5, textColor=SLATE, alignment=TA_RIGHT,
        ),
        "callout": ParagraphStyle(
            "callout", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, leading=11, textColor=INK, alignment=TA_LEFT,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.4, leading=9.8, textColor=INK, leftIndent=9,
            firstLineIndent=-8, alignment=TA_LEFT,
        ),
        "footer_note": ParagraphStyle(
            "footer_note", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=6.8, leading=8.8, textColor=MUTED, alignment=TA_LEFT,
        ),
    }


S = styles()


def P(text: str, style: str = "body") -> Paragraph:
    return Paragraph(text, S[style])


def C(text: str, style: str = "small") -> Paragraph:
    return Paragraph(text, S[style])


def logo_image() -> Image:
    im = PILImage.open(LOGO).convert("RGBA")
    bg = PILImage.new("RGB", im.size, "white")
    bg.paste(im, mask=im.split()[-1])
    buf = io.BytesIO()
    bg.save(buf, format="PNG")
    buf.seek(0)
    img = Image(buf, width=17 * mm, height=17 * mm)
    img.hAlign = "LEFT"
    return img


def header_footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(LM, 15 * mm, PAGE_W - RM, 15 * mm)
    canvas.setFont("Helvetica", 6.6)
    canvas.setFillColor(MUTED)
    canvas.drawString(LM, 10.5 * mm, "StitchCraft SA  |  Provisional quotation  |  Q-2026-PA02  |  12 December 2026")
    canvas.drawRightString(PAGE_W - RM, 10.5 * mm, "Page %d" % doc.page)
    canvas.restoreState()


def rule(color=SLATE, thickness=1.1, space_before=2, space_after=6):
    return HRFlowable(
        width="100%", thickness=thickness, color=color,
        spaceBefore=space_before, spaceAfter=space_after,
    )


def base_table_style(header=True, zebra=True):
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 0.35, BORDER),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
    ]
    if header:
        cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), SLATE),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, OCHRE),
        ]
    if zebra:
        cmds.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]))
    return TableStyle(cmds)


def build_story():
    story = []

    # Header
    header = Table(
        [[
            logo_image(),
            P("STITCHCRAFT SA<br/><font size=7.5 color='#64748B'>Practical soft furnishings &amp; blind repairs</font>", "brand"),
            P("PROVISIONAL QUOTATION<br/>Q-2026-PA02 (draft)<br/>12 December 2026", "meta"),
        ]],
        colWidths=[20 * mm, 102 * mm, 52 * mm],
    )
    header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story += [header, rule(OCHRE, 1.6, 5, 8)]

    # Metadata
    meta = Table(
        [
            [P("Prepared for", "label"), C("Sian Bester, Port Alfred, Eastern Cape")],
            [P("Project", "label"), C("Restring one dropped-off bamboo roller blind")],
            [P("Validity", "label"), C("14 calendar days, until 26 December 2026, subject to cord stock")],
            [P("Currency / tax", "label"), C("ZAR. Non-VAT vendor: no VAT charged.")],
        ],
        colWidths=[34 * mm, CONTENT_W - 34 * mm],
    )
    meta.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("LINEBELOW", (0, 0), (-1, -2), 0.25, BORDER),
    ]))
    story += [meta, Spacer(1, 6)]

    # Condition callout
    callout = Table(
        [[P(
            "<b>Important condition:</b> This quote assumes the bamboo slats, headrail, roller, cord lock and existing guide holes are sound. "
            "The blind was dropped off for inspection. If opening it reveals broken slats, missing guide rings, a seized cord lock, a warped roller "
            "or previous failed repairs, work stops and a written variation is issued before any extra work is done. No special-order cord will be "
            "ordered until the deposit is approved.",
            "callout",
        )]],
        colWidths=[CONTENT_W],
    )
    callout.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CREAM),
        ("LINEBEFORE", (0, 0), (0, -1), 3, OCHRE),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
    ]))
    story += [callout, Spacer(1, 7)]

    # 1. Quotation
    quote_tbl = Table(
        [
            [C("Scope", "th"), C("Total", "th")],
            [C("<b>Restring one bamboo roller blind.</b> Remove old/failed cord, inspect the cord path, cut and thread new UV-stable braided cord to the measured runs, re-tension, secure ends, test roll-up/roll-down and clean/QC. Cord quantity: 137 + 152 + 300 + 300 cm = 889 cm = 8.89 m; 9 m is cut from stock."), C("<b>R485</b>", "price")],
        ],
        colWidths=[134 * mm, 40 * mm],
        repeatRows=1,
    )
    quote_tbl.setStyle(base_table_style())
    quote_tbl.setStyle(TableStyle([
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("BACKGROUND", (0, 1), (-1, 1), GREEN_TINT),
    ]))
    story += [KeepTogether([P("1. Quotation", "h1"), quote_tbl]), Spacer(1, 6)]

    # 2. What is included
    lines = [
        [C("Line item", "th"), C("Basis", "th"), C("Amount", "th")],
        [C("UV-stable braided cord and findings"), C("8.89 m total cord, cut as 9 m from workshop stock. Standard R65 medium consumables tier covers cord, heat-sealed ends and basic findings. No courier: cord is from available stock/local purchase, not a special-order colour. Offcuts retained."), C("R65", "price")],
        [C("Technical re-cording labour"), C("1.75 hours x R240/hr: inspect blind, remove old cord, map the four runs, cut and thread new cord, re-tension, secure, test operation, clean and QC. Rate is the technical blind re-cording rate."), C("R420", "price")],
        [C("Travel / call-out"), C("Client dropped off the blind and the owner is currently in Port Alfred; no travel charge."), C("R0", "price")],
        [C("<b>Quotation total</b>", "label"), C(""), C("<b>R485</b>", "price")],
    ]
    lines_tbl = Table(lines, colWidths=[48 * mm, 90 * mm, 36 * mm], repeatRows=1)
    lines_tbl.setStyle(base_table_style())
    lines_tbl.setStyle(TableStyle([
        ("ALIGN", (2, 1), (2, -1), "RIGHT"),
        ("BACKGROUND", (0, -1), (-1, -1), CREAM),
        ("LINEABOVE", (0, -1), (-1, -1), 0.8, OCHRE),
    ]))
    story += [KeepTogether([P("2. What is included", "h1"), lines_tbl]), Spacer(1, 6)]

    # 3. Deposit and balance
    payments = [
        [C("", "th"), C("Amount", "th")],
        [C("Quotation total"), C("R485", "price")],
        [C("<b>Deposit to book and cut cord</b><br/>100% consumables + 50% labour (no travel)"), C("<b>R275</b>", "price")],
        [C("<b>Balance on completion / collection</b><br/>remaining 50% labour"), C("<b>R210</b>", "price")],
    ]
    pay_tbl = Table(payments, colWidths=[134 * mm, 40 * mm], repeatRows=1)
    pay_tbl.setStyle(base_table_style())
    pay_tbl.setStyle(TableStyle([
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("BACKGROUND", (0, 2), (-1, 2), GREEN_TINT),
    ]))
    story += [KeepTogether([P("3. Deposit and balance", "h1"), pay_tbl, Spacer(1, 2), P("Custom-cut cord is non-refundable once cut. Banking details are supplied on the final approved quote.", "tiny")]), Spacer(1, 6)]

    # 4. Assumptions
    assumptions = [
        "Measured cord runs are 137 cm + 152 cm + 300 cm + 300 cm = <b>889 cm = 8.89 m</b>. A 9 m length is cut from stock; final lengths are verified against the blind before cutting.",
        "Quote assumes a standard bamboo roll-up blind with sound slats, headrail, roller, cord lock and guide holes.",
        "Excludes replacement slats, ladder tape, headrail/cord lock/roller mechanism, brackets, valance/pelmet, refinishing, removal, re-installation and delivery.",
        "Cord is standard UV-stable braided polyester/nylon in an available colour/thickness. A special-order colour, thickness or a child-safe cleat will be repriced before ordering.",
        "The blind was dropped off <b>Monday morning, 14 December 2026</b>. Collection is from the Port Alfred work space on completion. No rush surcharge has been applied; target completion is Monday afternoon or by arrangement.",
        "<b>Location assumption:</b> no travel charge applies because StitchCraft SA is currently working in Port Alfred. If the job is delayed until after that changes, travel will be requoted before the deposit is accepted.",
        "Cord availability is subject to stock at the date the deposit clears.",
    ]
    assumption_items = [P("&bull; " + item, "bullet") for item in assumptions]
    story += [KeepTogether([P("4. Assumptions, exclusions and logistics", "h1"), *assumption_items]), Spacer(1, 5)]

    # 5. Terms
    terms = [
        "Quotations are valid for 14 calendar days; cord availability is subject to stock.",
        "Work and cord cutting begin only after cleared payment of 100% of consumables/courier/any agreed travel plus 50% of labour.",
        "The remaining 50% of labour is payable by Instant EFT or cash on completion/collection.",
        "The client-supplied blind is inspected at drop-off; StitchCraft SA cannot warrant pre-existing sun-rot, brittle bamboo, warped slats, failed cord locks, dye variation or previous repairs.",
        "Any genuine restringing or fitting snag reported within 14 days of handover is rectified at no charge.",
        "Work is carried out on the dropped-off blind; no site measure, installation or fit warranty for client-supplied window dimensions is included.",
        "StitchCraft SA is a non-VAT registered small business; no VAT is charged.",
    ]
    term_items = [P(f"{i}. {item}", "bullet") for i, item in enumerate(terms, 1)]
    story += [KeepTogether([P("5. Standard terms", "h1"), *term_items]), Spacer(1, 5)]

    # 6. Acceptance
    acceptance = Table(
        [[P("Client name", "label"), P("Signature", "label"), P("Date", "label")],
         [C("______________________________"), C("______________________________"), C("__________________")]],
        colWidths=[64 * mm, 64 * mm, 46 * mm],
    )
    acceptance.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story += [KeepTogether([
        P("6. Acceptance", "h1"),
        P("To accept, please confirm this quotation and pay the required deposit. Work starts after the deposit clears and the blind has been inspected.", "small"),
        Spacer(1, 7),
        acceptance,
        Spacer(1, 6),
        rule(BORDER, 0.5, 1, 3),
        P("Draft for Ian's review. Before sending: confirm the quote number and cord colour/thickness, add EFT details to the final approved version, confirm the no-travel condition still applies, and verify the client contact details in the private record. No quote or message has been sent.", "footer_note"),
    ])]

    return story


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
        title="Provisional quotation - bamboo roller blind restring",
        author="StitchCraft SA",
        subject="Q-2026-PA02 draft, Port Alfred, no travel charge",
    )
    frame = Frame(LM, BM, CONTENT_W, PAGE_H - TM - BM, id="main")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=header_footer)])
    doc.build(build_story())
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()

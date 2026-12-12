#!/usr/bin/env python3
"""Build the A4 client-facing provisional quotation PDF.

Run with the workspace venv:
    .venv/bin/python port-alfred-two-seater-quote/build_quote_pdf.py

The source text also lives in Client_Quote_Q-2026-PA01_DRAFT.md.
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
OUT = OUT_DIR / "Client_Quote_Q-2026-PA01_DRAFT.pdf"
LOGO = ROOT / "stitchcraft-sa" / "brand" / "stitchcraft-logo-black.png"

SLATE = colors.HexColor("#1E3A4C")
OCHRE = colors.HexColor("#B86B35")
CREAM = colors.HexColor("#F8F6F1")
GREEN = colors.HexColor("#1E8449")
BORDER = colors.HexColor("#CBD5E1")
INK = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#64748B")
LIGHT = colors.HexColor("#F1F5F9")

PAGE_W, PAGE_H = A4
LM = RM = 18 * mm
TM = 18 * mm
BM = 22 * mm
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
            fontSize=13, leading=16, textColor=SLATE, spaceBefore=10, spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=9.5, leading=12, textColor=SLATE, spaceBefore=8, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.5, leading=11.5, textColor=INK, alignment=TA_LEFT,
        ),
        "small": ParagraphStyle(
            "small", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.8, leading=10.5, textColor=INK, alignment=TA_LEFT,
        ),
        "tiny": ParagraphStyle(
            "tiny", parent=base["Normal"], fontName="Helvetica",
            fontSize=7, leading=9, textColor=MUTED, alignment=TA_LEFT,
        ),
        "label": ParagraphStyle(
            "label", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8, leading=10.5, textColor=SLATE, alignment=TA_LEFT,
        ),
        "th": ParagraphStyle(
            "th", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=7.8, leading=10, textColor=colors.white, alignment=TA_LEFT,
        ),
        "price": ParagraphStyle(
            "price", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8.5, leading=11, textColor=SLATE, alignment=TA_RIGHT,
        ),
        "callout": ParagraphStyle(
            "callout", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.5, leading=12, textColor=INK, alignment=TA_LEFT,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.8, leading=10.5, textColor=INK, leftIndent=9,
            firstLineIndent=-8, alignment=TA_LEFT,
        ),
        "footer_note": ParagraphStyle(
            "footer_note", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=7, leading=9, textColor=MUTED, alignment=TA_LEFT,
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
    canvas.line(LM, 16 * mm, PAGE_W - RM, 16 * mm)
    canvas.setFont("Helvetica", 6.8)
    canvas.setFillColor(MUTED)
    canvas.drawString(LM, 11 * mm, "StitchCraft SA  |  Provisional quotation  |  Q-2026-PA01  |  12 December 2026")
    canvas.drawRightString(PAGE_W - RM, 11 * mm, "Page %d" % doc.page)
    canvas.restoreState()


def rule(color=SLATE, thickness=1.1, space_before=2, space_after=8):
    return HRFlowable(
        width="100%", thickness=thickness, color=color,
        spaceBefore=space_before, spaceAfter=space_after,
    )


def base_table_style(header=True, zebra=True):
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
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
            P("STITCHCRAFT SA<br/><font size=7.5 color='#64748B'>Practical soft furnishings &amp; leather seat recovering</font>", "brand"),
            P("PROVISIONAL QUOTATION<br/>Q-2026-PA01 (draft)<br/>12 December 2026", "meta"),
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
    story += [header, rule(OCHRE, 1.6, 6, 10)]

    # Metadata
    meta = Table(
        [
            [P("Prepared for", "label"), C("[Client name], Port Alfred, Eastern Cape")],
            [P("Project", "label"), C("Recover two fixed seat pads, approximately 450 x 450 mm each, in genuine leather")],
            [P("Validity", "label"), C("14 calendar days, subject to leather stock at the date the deposit clears")],
            [P("Currency / tax", "label"), C("ZAR. Non-VAT vendor: no VAT charged.")],
        ],
        colWidths=[34 * mm, CONTENT_W - 34 * mm],
    )
    meta.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LINEBELOW", (0, 0), (-1, -2), 0.25, BORDER),
    ]))
    story += [meta, Spacer(1, 7)]

    # Condition callout
    callout = Table(
        [[P(
            "<b>Important condition:</b> The two seats are fixed to the wooden frame and appear to use traditional upholstery. "
            "The condition of the existing stuffing, webbing, springs and frame cannot be confirmed from measurements alone. "
            "The prices below are provisional until the seats have been inspected and, if necessary, opened up. "
            "No leather will be ordered or cut until the condition report and deposit are approved.",
            "callout",
        )]],
        colWidths=[CONTENT_W],
    )
    callout.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CREAM),
        ("LINEBEFORE", (0, 0), (0, -1), 3, OCHRE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("BOX", (0, 0), (-1, -1), 0.4, BORDER),
    ]))
    story += [callout, Spacer(1, 9)]

    # Options
    story += [P("1. Quotation options", "h1")]
    options_data = [
        [C("Option", "th"), C("Scope", "th"), C("Provisional total", "th")],
        [C("<b>1</b>"), C("On-site condition assessment in Port Alfred: measure both seats, inspect accessible underside/frame, photograph existing construction, confirm leather colour/grade, and issue a fixed written quotation within 24 hours. <b>Credited in full against Option 2 or 3 if accepted.</b>"), C("<b>R350</b>", "price")],
        [C("<b>2</b>"), C("<b>Recover only - existing padding sound.</b> Remove old covering and fixings, inspect, make pattern, cut and sew leather, stretch and tack/staple to the existing wooden frame, finish underside with a new dust cover where accessible."), C("<b>R3,870</b>", "price")],
        [C("<b>3</b>"), C("<b>Recover + replace padding.</b> Everything in Option 2, plus strip out failed loose stuffing and replace with two cut-to-size 35 kg/m3 high-density foam seats wrapped in wadding. No spring, webbing or timber-frame repairs included."), C("<b>R5,520</b>", "price")],
        [C("<b>4</b>"), C("Spring, webbing, hessian or timber-frame repairs, wood refinishing, or full traditional re-springing."), C("By separate written variation after strip-out. Not included above.", "small")],
    ]
    options = Table(options_data, colWidths=[15 * mm, 119 * mm, 40 * mm], repeatRows=1)
    options.setStyle(base_table_style())
    options.setStyle(TableStyle([
        ("ALIGN", (2, 1), (2, 3), "RIGHT"),
        ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#E8F5E9")),
    ]))
    story += [options, Spacer(1, 4), P("<b>Recommendation:</b> Start with Option 1. It protects both parties from a hidden-condition surprise on an old fixed-seat piece.", "small"), Spacer(1, 6)]

    # Option 2 breakdown
    story += [P("2. What is included in Option 2", "h1")]
    lines = [
        [C("Line item", "th"), C("Basis", "th"), C("Amount", "th")],
        [C("Genuine corrected-grain upholstery leather"), C("One whole hide, approx. 3.5-4.0 m2, colour from available stock. Includes supplier courier and 15% procurement/cutting-risk margin. Usable area for the two seats is approx. 0.9 m2; offcuts are retained for future repairs."), C("R1,820", "price")],
        [C("Leather findings and consumables"), C("Bonded nylon/polyester thread, leather needles, tacks/staples, piping cord, backing cloth and cambric dust cover. Includes 15% handling."), C("R250", "price")],
        [C("Technical workshop / on-site labour"), C("7.5 hours x R240/hr: strip old cover, inspect, pattern, cut, sew, fit, stretch, tack/staple corners, finish underside, clean and QC."), C("R1,800", "price")],
        [C("Travel / call-out"), C("Owner is currently in Port Alfred; no travel charge."), C("R0", "price")],
        [C("<b>Option 2 provisional total</b>", "label"), C(""), C("<b>R3,870</b>", "price")],
    ]
    lines_table = Table(lines, colWidths=[48 * mm, 90 * mm, 36 * mm], repeatRows=1)
    lines_table.setStyle(base_table_style())
    lines_table.setStyle(TableStyle([
        ("ALIGN", (2, 1), (2, -1), "RIGHT"),
        ("BACKGROUND", (0, -1), (-1, -1), CREAM),
        ("LINEABOVE", (0, -1), (-1, -1), 0.8, OCHRE),
    ]))
    story += [lines_table, Spacer(1, 7)]

    # Option 3 additions
    additions = [
        [C("Line item", "th"), C("Basis", "th"), C("Amount", "th")],
        [C("Two cut-to-size 35 kg/m3 high-density foam pads + wadding"), C("450 x 450 mm, thickness confirmed on site. Includes courier and 15% handling."), C("R1,050", "price")],
        [C("Additional labour"), C("2.5 hours x R240/hr to remove old stuffing, prepare base, shape/wrap foam and refit."), C("R600", "price")],
        [C("<b>Option 3 provisional total</b>", "label"), C("Option 2 + R1,650"), C("<b>R5,520</b>", "price")],
    ]
    add_table = Table(additions, colWidths=[48 * mm, 90 * mm, 36 * mm], repeatRows=1)
    add_table.setStyle(base_table_style())
    add_table.setStyle(TableStyle([
        ("ALIGN", (2, 1), (2, -1), "RIGHT"),
        ("BACKGROUND", (0, -1), (-1, -1), CREAM),
        ("LINEABOVE", (0, -1), (-1, -1), 0.8, OCHRE),
    ]))
    story += [KeepTogether([P("Option 3 additions", "h2"), add_table]), Spacer(1, 8)]

    # Payments
    story += [P("3. Deposit and balance", "h1")]
    payments = [
        [C("", "th"), C("Option 2", "th"), C("Option 3", "th")],
        [C("Provisional total"), C("R3,870", "price"), C("R5,520", "price")],
        [C("<b>Deposit to book and order leather</b><br/>100% materials/courier + 50% labour (no travel)"), C("<b>R2,970</b>", "price"), C("<b>R4,320</b>", "price")],
        [C("<b>Balance on completion</b><br/>remaining 50% labour"), C("<b>R900</b>", "price"), C("<b>R1,200</b>", "price")],
    ]
    pay_table = Table(payments, colWidths=[94 * mm, 40 * mm, 40 * mm], repeatRows=1)
    pay_table.setStyle(base_table_style())
    pay_table.setStyle(TableStyle([
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#E8F5E9")),
    ]))
    story += [pay_table, Spacer(1, 3), P("Custom-cut leather is non-refundable once cut. Banking details are supplied on the final approved quote.", "tiny"), Spacer(1, 7)]

    # Assumptions
    story += [P("4. Assumptions, exclusions and logistics", "h1")]
    assumptions = [
        "Dimensions are approximate; final measurements are taken with a steel tape before any leather is cut.",
        "Leather quoted is <b>genuine corrected-grain upholstery leather</b>. Full-grain, aniline, automotive-grade, special-order colour, faux leather or client-supplied leather will be repriced.",
        "Leather is a natural product sold by whole hide. One hide must be purchased even though the two seats use only part of it.",
        "New covers are <b>stretched and tacked/stapled to the fixed wooden frame</b>; they are not zipped or removable.",
        "Existing padding is assumed sound for Option 2. Hidden rot, damp or crumbly stuffing, insect damage, broken springs, failed webbing, protruding tacks or loose joints are excluded. Work stops and a written variation is issued before any extra work is done.",
        "No woodwork, frame repair, re-gluing, re-polishing, spring replacement or full traditional re-springing is included.",
        "<b>Location assumption:</b> no travel charge applies because StitchCraft SA is currently working in Port Alfred. If the job is scheduled after that changes, travel will be requoted before the deposit is accepted.",
        "Leather and foam availability are subject to supplier stock at the date the deposit clears.",
    ]
    for item in assumptions:
        story.append(P("&bull; " + item, "bullet"))
    story += [Spacer(1, 7)]

    # Terms
    story += [P("5. Standard terms", "h1")]
    terms = [
        "Quotations are valid for 14 calendar days; material availability is subject to supplier roll/hide stock.",
        "Production and material ordering begin only after cleared payment of 100% of sourced materials, courier and any agreed travel plus 50% of labour.",
        "The remaining 50% of labour is payable by Instant EFT or cash on completion/collection.",
        "Client-supplied leather is inspected before cutting; StitchCraft SA cannot warrant pre-existing flaws, sun-rot, dye-lot variation, skew or shrinkage.",
        "Any genuine stitching or fitting snag reported within 14 days of handover is rectified at no charge.",
        "Where StitchCraft SA measures on site, it stands behind the fit. Where work proceeds strictly on client-supplied measurements without a site visit, fit alterations are billed at standard bench rates.",
        "StitchCraft SA is a non-VAT registered small business; no VAT is charged.",
    ]
    for i, item in enumerate(terms, 1):
        story.append(P(f"{i}. {item}", "bullet"))
    story += [Spacer(1, 8)]

    # Acceptance
    story += [P("6. Acceptance", "h1")]
    story += [P("To accept, please confirm the selected option, leather colour/grade, and pay the required deposit. The R350 assessment fee is credited in full against an accepted Option 2 or 3.", "small"), Spacer(1, 10)]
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
    story += [acceptance, Spacer(1, 8), rule(BORDER, 0.5, 2, 4)]
    story += [P("Draft for Ian's review. Before sending: insert the client's name, confirm the quote number, choose the correct trading name/header, and add EFT details to the final approved version.", "footer_note")]

    return story


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
        title="Provisional quotation - leather recover of two fixed seats",
        author="StitchCraft SA",
        subject="Q-2026-PA01 draft, Port Alfred, no travel charge",
    )
    frame = Frame(LM, BM, CONTENT_W, PAGE_H - TM - BM, id="main")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=header_footer)])
    doc.build(build_story())
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()

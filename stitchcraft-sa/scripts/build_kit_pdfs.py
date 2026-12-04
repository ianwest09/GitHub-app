#!/usr/bin/env python3
"""
Builds visually polished, print-ready A4 PDFs for StitchCraft SA:
1. stitchcraft-sa/kit/The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf (12-page paid digital product)
2. stitchcraft-sa/kit/Free_Sample_Overberg_Room_Textile_Audit.pdf (2-page free lead magnet)
3. stitchcraft-sa/operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf (5-page internal & B2B field pack)
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, Line, String, Polygon, Circle

os.makedirs("stitchcraft-sa/kit", exist_ok=True)
os.makedirs("stitchcraft-sa/operations", exist_ok=True)

# Brand Colours — Overberg Coastal Slate, Fynbos Ochre & Natural Linen
C_SLATE = colors.HexColor("#1E3A4C")
C_SLATE_MID = colors.HexColor("#2E556E")
C_OCHRE = colors.HexColor("#B86B35")
C_CREAM = colors.HexColor("#F8F6F1")
C_ICE = colors.HexColor("#EAF1F5")
C_GREEN_BG = colors.HexColor("#E8F5E9")
C_AMBER_BG = colors.HexColor("#FFF8E1")
C_RED_BG = colors.HexColor("#FDEDEC")
C_TEXT = colors.HexColor("#1E293B")
C_MUTED = colors.HexColor("#475569")
C_BORDER = colors.HexColor("#CBD5E1")

PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - 32 * mm

styles = getSampleStyleSheet()
S_H1 = ParagraphStyle(
    "H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=15,
    leading=19, textColor=C_SLATE, spaceBefore=2, spaceAfter=6
)
S_H2 = ParagraphStyle(
    "H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.5,
    leading=15, textColor=C_SLATE_MID, spaceBefore=8, spaceAfter=4
)
S_BODY = ParagraphStyle(
    "Body", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2,
    leading=13, textColor=C_TEXT, spaceAfter=5
)
S_SMALL = ParagraphStyle(
    "Small", parent=styles["Normal"], fontName="Helvetica", fontSize=8.2,
    leading=11.2, textColor=C_MUTED, spaceAfter=3
)
S_TH = ParagraphStyle(
    "TH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.4,
    leading=10.5, textColor=colors.white
)
S_TD = ParagraphStyle(
    "TD", parent=styles["Normal"], fontName="Helvetica", fontSize=8.3,
    leading=11.0, textColor=C_TEXT
)
S_TD_BOLD = ParagraphStyle(
    "TDB", parent=S_TD, fontName="Helvetica-Bold"
)
S_CALLOUT = ParagraphStyle(
    "Callout", parent=styles["Normal"], fontName="Helvetica", fontSize=8.8,
    leading=12.5, textColor=C_TEXT
)


def make_callout(title, body_html, bg=C_ICE, accent=C_SLATE):
    p = Paragraph(f"<b><font color='{accent.hexval()}'>{title}</font></b><br/>{body_html}", S_CALLOUT)
    t = Table([[p]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, accent),
        ("BOX", (0, 0), (-1, -1), 0.5, C_BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def make_section_bar(module_tag, title):
    p1 = Paragraph(f"<font color='#F8F6F1' size='8'><b>{module_tag}</b></font><br/><font color='#FFFFFF' size='13'><b>{title}</b></font>", S_BODY)
    t = Table([[p1]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_SLATE),
        ("LINEBELOW", (0, 0), (-1, -1), 2.5, C_OCHRE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def styled_table(headers, rows, col_widths, zebra=True):
    data = [[Paragraph(h, S_TH) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(cell), S_TD) if not isinstance(cell, Paragraph) else cell for cell in r])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), C_SLATE),
        ("GRID", (0, 0), (-1, -1), 0.5, C_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]
    if zebra:
        for i in range(1, len(data)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), C_CREAM))
    t.setStyle(TableStyle(cmds))
    return t


def draw_measurement_diagrams():
    """Creates a crisp architectural vector diagram showing Track Face-Fix vs Roman Recess measuring."""
    w = CONTENT_W
    h = 68 * mm
    d = Drawing(w, h)

    # Outer card backgrounds
    half = (w - 6 * mm) / 2
    d.add(Rect(0, 0, half, h, fillColor=C_CREAM, strokeColor=C_BORDER, strokeWidth=0.7))
    d.add(Rect(half + 6 * mm, 0, half, h, fillColor=C_CREAM, strokeColor=C_BORDER, strokeWidth=0.7))

    # --- LEFT DIAGRAM: CURTAIN TRACK (FACE-FIX OVERHANG) ---
    d.add(String(8, h - 13, "DIAGRAM A: FACE-FIX CURTAIN TRACK & DROP", fontName="Helvetica-Bold", fontSize=8.5, fillColor=C_SLATE))
    # Floor line
    fx1, fx2, fy = 14, half - 14, 16
    d.add(Line(fx1, fy, fx2, fy, strokeColor=C_SLATE, strokeWidth=1.5))
    d.add(String(fx1, fy - 9, "Finished Floor Line (Deduct 10mm clearance)", fontName="Helvetica", fontSize=7, fillColor=C_MUTED))

    # Window recess box
    wx, wy, ww, wh = 52, 54, half - 104, 88
    d.add(Rect(wx, wy, ww, wh, fillColor=colors.white, strokeColor=C_SLATE_MID, strokeWidth=1.2))
    d.add(Line(wx + ww / 2, wy, wx + ww / 2, wy + wh, strokeColor=C_BORDER, strokeWidth=0.8))
    d.add(String(wx + 12, wy + wh / 2, "Window Glass", fontName="Helvetica", fontSize=7, fillColor=C_MUTED))
    # Sill
    d.add(Rect(wx - 5, wy - 4, ww + 10, 4, fillColor=C_BORDER, strokeColor=C_SLATE_MID, strokeWidth=0.6))

    # Curtain Track above window (extending 150-200mm each side)
    tx1, tx2, ty = 26, half - 26, wy + wh + 14
    d.add(Rect(tx1, ty, tx2 - tx1, 4, fillColor=C_SLATE, strokeColor=C_SLATE))
    # Width dimension arrow
    ay = ty + 10
    d.add(Line(tx1, ay, tx2, ay, strokeColor=C_OCHRE, strokeWidth=1.2))
    d.add(Line(tx1, ay - 3, tx1, ay + 3, strokeColor=C_OCHRE, strokeWidth=1.2))
    d.add(Line(tx2, ay - 3, tx2, ay + 3, strokeColor=C_OCHRE, strokeWidth=1.2))
    d.add(String(tx1 + 12, ay + 4, "1. MEASURE FULL TRACK WIDTH (End-to-End)", fontName="Helvetica-Bold", fontSize=7.2, fillColor=C_OCHRE))

    # Side overhang note
    d.add(String(tx1, ty - 9, "+150-200mm", fontName="Helvetica-Bold", fontSize=6.5, fillColor=C_SLATE_MID))
    d.add(String(tx2 - 48, ty - 9, "+150-200mm", fontName="Helvetica-Bold", fontSize=6.5, fillColor=C_SLATE_MID))

    # Drop arrows (Floor drop & Sill drop)
    dx_floor = tx2 - 8
    d.add(Line(dx_floor, ty, dx_floor, fy + 3, strokeColor=C_OCHRE, strokeWidth=1.1))
    d.add(Line(dx_floor - 3, fy + 3, dx_floor + 3, fy + 3, strokeColor=C_OCHRE, strokeWidth=1.1))
    d.add(String(dx_floor - 90, fy + 18, "2A. Floor Drop (-10mm)", fontName="Helvetica-Bold", fontSize=6.6, fillColor=C_OCHRE))

    dx_sill = tx1 + 8
    sill_bot = wy - 16
    d.add(Line(dx_sill, ty, dx_sill, sill_bot, strokeColor=C_SLATE_MID, strokeWidth=1.0, strokeDashArray=[2, 2]))
    d.add(String(dx_sill + 4, sill_bot - 4, "2B. Sill Drop (+150mm)", fontName="Helvetica", fontSize=6.5, fillColor=C_SLATE_MID))

    # --- RIGHT DIAGRAM: ROMAN BLIND (INSIDE RECESS 3-POINT RULE) ---
    ox = half + 6 * mm
    d.add(String(ox + 8, h - 13, "DIAGRAM B: INSIDE-RECESS ROMAN BLIND (3-PT)", fontName="Helvetica-Bold", fontSize=8.0, fillColor=C_SLATE))

    rx, ry, rw, rh = ox + 36, 26, half - 72, 122
    d.add(Rect(rx, ry, rw, rh, fillColor=colors.white, strokeColor=C_SLATE, strokeWidth=1.6))

    # Stacked Roman folds at top
    for i in range(3):
        fy_fold = ry + rh - 10 - i * 8
        d.add(Line(rx + 4, fy_fold, rx + rw - 4, fy_fold, strokeColor=C_SLATE_MID, strokeWidth=0.9))

    # 3 Width lines (Top, Middle, Bottom)
    for idx_w, (wy_pos, lbl) in enumerate([
        (ry + rh - 34, "Width 1: Top"),
        (ry + rh / 2 + 2, "Width 2: Middle"),
        (ry + 16, "Width 3: Bottom"),
    ]):
        d.add(Line(rx + 2, wy_pos, rx + rw - 2, wy_pos, strokeColor=C_OCHRE, strokeWidth=1.0, strokeDashArray=[3, 2]))
        d.add(String(rx + 8, wy_pos + 3, lbl, fontName="Helvetica-Bold", fontSize=6.8, fillColor=C_OCHRE))

    # Vertical drop arrow
    vx = rx + rw - 10
    d.add(Line(vx, ry + rh - 2, vx, ry + 2, strokeColor=C_SLATE_MID, strokeWidth=1.1))
    d.add(String(vx - 82, ry + rh / 2 - 14, "Drop: Left, Mid, Right", fontName="Helvetica-Bold", fontSize=6.5, fillColor=C_SLATE_MID))

    # Safety cleat on right wall
    cx, cy = rx + rw + 10, ry + 48
    d.add(Circle(cx, cy, 2.5, fillColor=C_OCHRE, strokeColor=C_SLATE))
    d.add(Circle(cx, cy - 8, 2.5, fillColor=C_OCHRE, strokeColor=C_SLATE))
    d.add(String(cx - 8, cy - 19, "Cleat", fontName="Helvetica-Bold", fontSize=6.5, fillColor=C_SLATE))

    d.add(String(ox + 12, 10, "Rule: Record SMALLEST of the 3 widths (deduct 10mm clearance).", fontName="Helvetica-Bold", fontSize=7.0, fillColor=C_SLATE))
    return d


def draw_fullness_diagram():
    """Creates a clean visual comparison of Skimpy 1.4x vs Hospitality 2.0x-2.2x Curtain Fullness."""
    w = CONTENT_W
    h = 34 * mm
    d = Drawing(w, h)
    half = (w - 6 * mm) / 2
    d.add(Rect(0, 0, half, h, fillColor=C_RED_BG, strokeColor=C_BORDER, strokeWidth=0.7))
    d.add(Rect(half + 6 * mm, 0, half, h, fillColor=C_GREEN_BG, strokeColor=C_BORDER, strokeWidth=0.7))

    d.add(String(8, h - 12, "BAD: SKIMPY 1.4x QUOTE (Stretched Flat, Light Gap)", fontName="Helvetica-Bold", fontSize=7.4, fillColor=colors.HexColor("#922B21")))
    # Flat lines + wide clear gap
    d.add(Line(14, h - 25, half / 2 - 22, h - 25, strokeColor=colors.HexColor("#922B21"), strokeWidth=2.2))
    d.add(Line(half / 2 + 22, h - 25, half - 14, h - 25, strokeColor=colors.HexColor("#922B21"), strokeWidth=2.2))
    d.add(String(half / 2 - 10, h - 28, "GAP!", fontName="Helvetica-Bold", fontSize=7.2, fillColor=colors.HexColor("#922B21")))
    d.add(String(10, 8, "3 drops on 2.8m track = fails TGCSA closure & leaks 05:15 sun.", fontName="Helvetica", fontSize=6.8, fillColor=C_TEXT))

    ox = half + 6 * mm
    d.add(String(ox + 8, h - 12, "GOOD: HOSPITALITY 2.0x-2.2x FULLNESS (Deep Pleats)", fontName="Helvetica-Bold", fontSize=7.4, fillColor=colors.HexColor("#1E8449")))
    # Wave/pleat zigzag with centre overlap
    px = ox + 14
    step = 9
    while px < ox + half - 22:
        d.add(Line(px, h - 21, px + step / 2, h - 29, strokeColor=colors.HexColor("#1E8449"), strokeWidth=1.6))
        d.add(Line(px + step / 2, h - 29, px + step, h - 21, strokeColor=colors.HexColor("#1E8449"), strokeWidth=1.6))
        px += step
    d.add(String(ox + 10, 8, "4 full drops on 2.8m track = 150mm overlap, thermal & light seal.", fontName="Helvetica", fontSize=6.8, fillColor=C_TEXT))
    return d


def header_footer_kit(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(C_BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(16 * mm, PAGE_H - 12 * mm, PAGE_W - 16 * mm, PAGE_H - 12 * mm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(C_SLATE)
        canvas.drawString(16 * mm, PAGE_H - 10 * mm, "THE GUESTHOUSE TEXTILE MANAGEMENT KIT (SA EDITION)")
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(C_MUTED)
        canvas.drawRightString(PAGE_W - 16 * mm, PAGE_H - 10 * mm, "StitchCraft SA — Bredasdorp & Overberg")

        canvas.line(16 * mm, 12 * mm, PAGE_W - 16 * mm, 12 * mm)
        canvas.drawString(16 * mm, 8 * mm, "v1.0 South African Hospitality Field Guide & Printable Forms Pack | Currency: ZAR")
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.drawRightString(PAGE_W - 16 * mm, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_paid_kit_pdf():
    out_path = "stitchcraft-sa/kit/The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf"
    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="The Guesthouse Textile Management Kit (SA Edition)",
        author="StitchCraft SA — Bredasdorp"
    )
    story = []

    # ================= PAGE 1: COVER PAGE =================
    cover_inner = [
        [Paragraph("<font color='#F8F6F1' size='9'><b>SOUTH AFRICAN HOSPITALITY OPERATIONS FIELD GUIDE &amp; TEMPLATES PACK</b></font>",
                   ParagraphStyle("CovTag", fontName="Helvetica-Bold", fontSize=9, leading=13))],
        [Paragraph("<font color='#FFFFFF'><b>THE GUESTHOUSE TEXTILE<br/>MANAGEMENT KIT</b></font>",
                   ParagraphStyle("CovTitle", fontName="Helvetica-Bold", fontSize=22, leading=28, spaceBefore=6, spaceAfter=6))],
        [Paragraph("<font color='#E2E8F0'><i>A Practical Field Guide for Curtains, Blinds and Soft Furnishings</i></font>",
                   ParagraphStyle("CovSub", fontName="Helvetica-Oblique", fontSize=12, leading=16, spaceAfter=8))],
        [Paragraph("<font color='#CBD5E1'>Built for Independent South African Guesthouses, B&amp;Bs, Boutique Lodges &amp; Self-Catering Managers</font>",
                   ParagraphStyle("CovFoot", fontName="Helvetica", fontSize=9, leading=13))],
    ]
    cover_banner = Table(cover_inner, colWidths=[CONTENT_W])
    cover_banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_SLATE),
        ("LINEBELOW", (0, -1), (-1, -1), 4, C_OCHRE),
        ("LEFTPADDING", (0, 0), (-1, -1), 18),
        ("RIGHTPADDING", (0, 0), (-1, -1), 18),
        ("TOPPADDING", (0, 0), (0, 0), 22),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 22),
        ("TOPPADDING", (0, 1), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -2), 2),
    ]))
    story.append(cover_banner)
    story.append(Spacer(1, 8 * mm))

    story.append(Paragraph("What Is Inside Your Practical Kit (Zero Theory — Ready for Your Clipboard &amp; Laundry Wall)", S_H2))
    toc_rows = [
        ["Module 1 (p. 2)", "TGCSA Star-Grading Quick-Reference & Annual SA Hospitality Calendar", "Prevents 0-point curtain/blind grading deductions"],
        ["Module 2 (p. 3)", "Printable 15-Minute Room Textile & Guest-Sleep Inspection Form", "Photocopy 1 sheet per room post-January & pre-Spring"],
        ["Module 3 (p. 4–5)", "Architectural Curtain & Roman Blind Measuring Guide + Worksheet", "Eliminates side-light leaks & skew-recess blind jams"],
        ["Module 4 (p. 6–7)", "True Fullness Guide + SA Coastal UV & Salt Hardware Spec Matrix", "3-pass vs 1-pass linings, Martindale rubs & nylon hooks"],
        ["Module 5 (p. 8)", "Repair vs Retrofit vs Replace Scorer & Sun-Edge Tug Test", "How detachable blockout retrofits save 55%–65% vs new"],
        ["Module 6 (p. 9–10)", "Bilingual (English / Afrikaans) Laundry Care Wall Card & Stain Rescue", "Stops staff shrinking curtains or melting coated linings"],
        ["Module 7 (p. 11–12)", "Seasonal Maintenance Log, Apples-to-Apples Quote Sheet & ZAR Budget", "Includes R12/occupied-night reserve & 28 Feb tax planner"],
    ]
    story.append(styled_table(["Section", "Operational Tool Included", "Commercial Purpose"], toc_rows, [28 * mm, 88 * mm, 62 * mm]))
    story.append(Spacer(1, 6 * mm))

    story.append(make_callout(
        "COMPANION EDITABLE SPREADSHEET WORKBOOK INCLUDED (.XLSX / GOOGLE SHEETS)",
        "Open <b>Guesthouse_Textile_Management_Workbook_ZAR.xlsx</b> alongside this PDF for automatic room-register lifespan tracking, "
        "live Repair-vs-Replace cost savings, a True Fullness Quote Comparator that flags skimpy &lt;1.8x quotes, and your ZAR Annual Maintenance Budget.",
        bg=C_CREAM, accent=C_OCHRE
    ))
    story.append(Spacer(1, 6 * mm))

    story.append(make_callout(
        "OVERBERG & CAPE AGULHAS HOSPITALITY REBATE VOUCHER (WORTH R295.00)",
        "Operate a guesthouse, B&amp;B, or self-catering property in <b>Bredasdorp, Napier, Arniston, Struisbaai, L'Agulhas, or Elim</b>? "
        "StitchCraft SA will credit <b>100% of your Kit purchase price (up to R295)</b> off your first custom curtain, Roman blind, or detachable blockout order of R2,500 or more.",
        bg=C_GREEN_BG, accent=C_SLATE
    ))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(
        "<b>Published by StitchCraft SA</b> — Specialist Curtains, Roman Blinds &amp; Soft Furnishings | Bredasdorp, Western Cape | WhatsApp: <b>+27 67 296 5711</b>",
        S_SMALL
    ))
    story.append(PageBreak())

    # ================= PAGE 2: MODULE 1 — TGCSA & SEASONAL CALENDAR =================
    story.append(make_section_bar("MODULE 1 — INDUSTRY STANDARDS & TIMING", "TGCSA Star-Grading Rules & The SA Hospitality Calendar"))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "Guest sleep quality is the #1 driver of 5-star reviews, yet curtains and blinds are typically neglected until a guest complains about "
        "05:15 summer sun or a Tourism Grading Council of South Africa (TGCSA) assessor deducts points. Below are the exact operational standards "
        "every South African establishment should maintain:", S_BODY
    ))

    tgcsa_rows = [
        ["1. Zero-Point Defect Trigger", "Curtains with fraying hems, stains, holes, sun-rot tears, mould, or damaged blinds score 0 points ('Unacceptable') under TGCSA Section 2.5.", "Run the Sun-Edge Tug Test & hem check every January and August."],
        ["2. Full Closure & Width", "Window dressings must draw easily and completely across the full width and height of every bedroom window with generous centre overlap.", "Insist on >=2.0x fullness (never budget 1.4x-1.5x stretched drops)."],
        ["3. Effective Blockout", "3- to 5-star establishments must provide effective light exclusion/blockout for daytime and early-morning guest sleep.", "Specify softened 3-pass coastal blockout lining + 150-200mm track overhang."],
        ["4. Ground-Floor Privacy", "TGCSA Core Criteria require ground-floor & courtyard bedrooms to offer daytime privacy WITHOUT blocking natural daylight.", "Fit double tracks with washable voile sheers behind main blockout curtains."],
        ["5. Universal Accessibility", "Curtains should be fitted with pull-rods/closing wands (saves fabric from sunscreen-stained hands!) and avoid disorienting busy patterns.", "Fit 100cm acrylic/metal pull-wands on all wide bedroom & patio tracks."],
        ["6. Coordinated Scatters", "TGCSA Bedding & Linen criteria reward clean, coordinated scatter cushions and throws with zero flat/lumpy inners.", "Use 55x55cm inners inside 50x50cm zipped covers for a crisp, plump finish."],
    ]
    story.append(styled_table(["TGCSA Focus Area", "Official Grading & Guest Expectation", "Practical Operator Fix"], tgcsa_rows, [36 * mm, 76 * mm, 66 * mm]))
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("The South African Guesthouse 4-Season Textile Maintenance Rhythm", S_H2))
    cal_rows = [
        ["Mid-January (12–31 Jan)", "Post-Summer Peak Audit (Golden Window)", "Inspect every unit after peak summer check-outs while cash flow is strong and mid-week occupancy dips. Book lining retrofits, zip fixes & blind re-cording."],
        ["February (1–27 Feb)", "Pre-SARS Tax-Year-End Maintenance", "Complete bona fide repairs and like-for-like replacements of worn curtains/cushions before the 28 February South African tax year-end (confirm with your accountant)."],
        ["May (Autumn)", "Winter Damp, Mould & Thermal Prep", "Unhook & wash detachable linings; check south-facing coastal windows for condensation mildew; add thermal interlining to cold farm/stone cottages."],
        ["September / October", "Pre-Season Readiness & Spare Hardware", "Lubricate curtain tracks with dry silicone spray (never oil!), replace brittle plastic hooks with coastal nylon hooks, and order fresh stoep cushion covers."],
    ]
    story.append(styled_table(["SA Calendar Window", "Operational Milestone", "Actions to Complete"], cal_rows, [36 * mm, 52 * mm, 90 * mm]))
    story.append(PageBreak())

    # ================= PAGE 3: PRINTABLE FORM 1 — 15-MIN ROOM AUDIT =================
    story.append(make_section_bar("MODULE 2 — PRINTABLE CLIPBOARD FORM", "Room-by-Room 15-Minute Textile & TGCSA Readiness Audit"))
    story.append(Spacer(1, 3 * mm))
    meta_t = Table([
        [Paragraph("<b>Establishment:</b> ___________________________", S_TD),
         Paragraph("<b>Room / Unit #:</b> _______________", S_TD),
         Paragraph("<b>Date:</b> ____/____/202__", S_TD)],
        [Paragraph("<b>Window Aspect (N/S/E/W/Sea):</b> ______________", S_TD),
         Paragraph("<b>Checked By:</b> _________________", S_TD),
         Paragraph("<b>Next Check-In:</b> ____________", S_TD)],
    ], colWidths=[72 * mm, 56 * mm, 50 * mm])
    meta_t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, C_BORDER), ("BACKGROUND", (0, 0), (-1, -1), C_CREAM), ("PADDING", (0, 0), (-1, -1), 5)]))
    story.append(meta_t)
    story.append(Spacer(1, 3 * mm))

    audit_rows = [
        ["1", "Full Width Closure: Curtains draw smoothly and overlap >=120mm in centre with zero street/courtyard gaps.", "[  ]", "[  ]", "[  ]", ""],
        ["2", "05:15 Daylight Test: Close curtains at midday — zero pinholes, peeled acrylic patches, or harsh top/side light bleed.", "[  ]", "[  ]", "[  ]", ""],
        ["3", "Ground-Floor Daytime Privacy: Voile sheer or dual blind fitted so guests have daylight without exposure.", "[  ]", "[  ]", "[  ]", ""],
        ["4", "Heading Tape & Hooks: No brown rust marks from steel hooks/eyelets; no pulled strings or drooping end corners.", "[  ]", "[  ]", "[  ]", ""],
        ["5", "Sun-Edge & Bottom Hems: Gently tug sun-facing leading edges — zero fabric tearing ('sun-rot'), fraying, or damp spots.", "[  ]", "[  ]", "[  ]", ""],
        ["6", "Tracks, Gliders & Pull-Wands: Gliders run smoothly; pull-wands intact so guests don't grab fabric with oily hands.", "[  ]", "[  ]", "[  ]", ""],
        ["7", "Roman / Roller Blinds: Lift cords unfrayed, folds stack dead-level, and safety wall cleat is firmly anchored.", "[  ]", "[  ]", "[  ]", ""],
        ["8", "Bed Scatters & Runners: Covers clean, colourfast, zero burst zip teeth; inners plump (bounce back in 3 seconds).", "[  ]", "[  ]", "[  ]", ""],
        ["9", "Occasional Chairs & Headboards: Piping intact, zero sunscreen/beverage marks, seams tight on arms and cushions.", "[  ]", "[  ]", "[  ]", ""],
        ["10", "Stoep / Patio Cushions: Non-corroding nylon coil zips working; foam dry with zero black mildew odour.", "[  ]", "[  ]", "[  ]", ""],
        ["11", "Bathroom Window Covering: Moisture-safe blind or washable curtain completely free of mould spots.", "[  ]", "[  ]", "[  ]", ""],
        ["12", "Spare Hooks & Emergency Kit: 5x spare nylon hooks and 2x spare track gliders in housekeeping cupboard.", "[  ]", "[  ]", "[  ]", ""],
    ]
    story.append(styled_table(["#", "Inspection Checkpoint (Photocopy 1 Sheet Per Room)", "Pass", "Soon", "Urgent", "Notes / Measurements"], audit_rows, [8 * mm, 88 * mm, 12 * mm, 12 * mm, 14 * mm, 44 * mm]))
    story.append(Spacer(1, 4 * mm))
    story.append(make_callout(
        "PRIORITY ACTION SUMMARY FOR THIS ROOM",
        "<b>1. Urgent 48-Hr Fix (Before Next Guest):</b> _____________________________________________________________________<br/>"
        "<b>2. Off-Peak Retrofit / Replacement (Next 30 Days):</b> ____________________________________ <b>Est. ZAR:</b> R ____________",
        bg=C_CREAM, accent=C_SLATE
    ))
    story.append(PageBreak())

    # ================= PAGE 4: MODULE 3A — VISUAL MEASURING GUIDE =================
    story.append(make_section_bar("MODULE 3 — FOOLPROOF MEASURING", "How to Measure Windows Like a Curtain Maker (In Millimetres)"))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "90% of expensive curtain and blind mistakes happen because someone measured the <b>window glass</b> with a cloth sewing tape instead of measuring "
        "the <b>track or recess</b> with a rigid steel tape in millimetres (mm). Follow these two diagrams every time:", S_BODY
    ))
    story.append(draw_measurement_diagrams())
    story.append(Spacer(1, 4 * mm))

    m_rules = [
        ["Rule 1: Always Use Millimetres (mm) & a Steel Tape", "Cloth sewing tapes stretch by up to 25mm over a 2.5m patio door. Write '2450mm', never '2m 45 and a bit'."],
        ["Rule 2: Measure the Track, Not the Window!", "If a track is already installed, measure the exact track length end-to-end. If fitting a NEW track, extend 150–200mm past the window reveal on BOTH sides and 120–150mm above the lintel to block side/top light leaks."],
        ["Rule 3: Choose One of 3 Standard Curtain Drops", "(A) Sill Drop: End 150mm BELOW the sill (unless blocked by a desk/heater -> stop 15mm above sill). (B) Floor Drop: Measure from top of track to floor at Left, Middle & Right -> take SMALLEST drop minus 10–15mm clearance so hems stay clean."],
        ["Rule 4: Inside-Recess Blinds = 3-Point Rule", "Old Overberg stone, brick, and thatch cottages NEVER have square plaster reveals! Measure Width at Top, Middle & Bottom -> give your maker the SMALLEST width (note 'Recess Size' so the maker deducts 10mm working clearance)."],
        ["Rule 5: Check Obstacles Before Ordering", "Look for protruding window handles, burglar bars, air-conditioners, curtain pelmets, and skirting boards before choosing inside-recess vs face-fix."],
    ]
    story.append(styled_table(["Golden Measuring Rule", "Exact Step-by-Step Field Instruction"], m_rules, [56 * mm, 122 * mm]))
    story.append(PageBreak())

    # ================= PAGE 5: MODULE 3B — PRINTABLE MEASUREMENT WORKSHEET =================
    story.append(make_section_bar("MODULE 3 — PRINTABLE WORKSHEET", "Multi-Window Curtain & Blind Measurement Sheet"))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "<b>Tip:</b> Fill in one row per window (all figures in <b>mm</b>), snap one clear straight-on photo of each window showing the floor and ceiling space above, "
        "and send both to your curtain maker for an accurate quote without wasted call-outs.", S_BODY
    ))
    mw_headers = ["Win #", "Room Name", "Curtain or Blind?", "Mount (Track / Rod / Recess)", "Width: Top / Full Track (mm)", "Width: Mid & Bot (Recess mm)", "Drop: Left / Mid / Right (mm)", "Obstacles / Lining Notes"]
    mw_rows = [[str(i), "", "", "", "", "", "", ""] for i in range(1, 10)]
    t_mw = styled_table(mw_headers, mw_rows, [11 * mm, 24 * mm, 20 * mm, 24 * mm, 24 * mm, 24 * mm, 25 * mm, 26 * mm])
    # Increase row height for handwriting
    t_mw.setStyle(TableStyle([("BOTTOMPADDING", (0, 1), (-1, -1), 14)]))
    story.append(t_mw)
    story.append(Spacer(1, 5 * mm))
    story.append(make_callout(
        "CUSHION & BOLSTER MEASUREMENT QUICK-NOTE (IF ORDERING MATCHING COVERS)",
        "Measure cushion covers <b>seam-to-seam pulled taut</b> (not over the curve of a flat old inner). Pro Hospitality Tip: For a crisp boutique hotel look, "
        "order covers at <b>500mm x 500mm</b> and stuff them with <b>550mm x 550mm</b> high-density hollowfibre or feather-feel inners.",
        bg=C_ICE, accent=C_SLATE
    ))
    story.append(PageBreak())

    # ================= PAGE 6: MODULE 4A — FULLNESS & HEADING SELECTION =================
    story.append(make_section_bar("MODULE 4 — SELECTION & FULLNESS", "Choosing the Right Window Heading & Avoiding 'The Skimpy Curtain Trap'"))
    story.append(Spacer(1, 3 * mm))
    story.append(draw_fullness_diagram())
    story.append(Spacer(1, 4 * mm))

    head_rows = [
        ["Standard Woven Pencil Pleat Tape", "2.0x – 2.2x", "Guest bedrooms, heritage cottages, detachable linings", "Most versatile & practical; allows hooking a separate washable 3-pass lining onto the back pocket.", "Guests yanking un-wanded edges — always fit pull-wands!"],
        ["Double / Triple Pinch Pleat", "2.2x – 2.5x", "4–5 star boutique suites, lounges, formal dining", "Tailored permanent pleats that always stack neatly; highest visual luxury perception.", "Uses 15%–20% more fabric; lining is usually sewn-in rather than clip-off."],
        ["S-Fold / Wave Heading", "2.0x – 2.2x", "Modern sea-view sliding doors, wide glass walls", "Glides effortlessly on dedicated wave-glider cord tracks; stacks compactly off the view.", "Requires dedicated Wave track; ceiling/bracket depth must clear 120mm wave projection."],
        ["Eyelet (Ring Top) on Pole", "1.8x – 2.0x", "Casual inland self-catering bedrooms (Low-UV/Low-Salt)", "Fast to slide on wooden/aluminium poles.", "AVOID cheap metal eyelets at the coast (rust rings!) & leaks halo light above pole."],
        ["Custom Stacked Roman Blind", "1.05x (Flat)", "Kitchens, bathrooms, deep thatch cottage reveals", "Uses ~50% less fabric than floor curtains; neat architectural look above sinks/desks.", "Must use brass/nylon cord guides & child-safe wall cleats; check damp airflow."],
    ]
    story.append(styled_table(["Heading / Treatment Style", "True Fullness", "Best Guesthouse Application", "Commercial Advantage", "Coastal / Operational Watch-Out"], head_rows, [32 * mm, 18 * mm, 36 * mm, 48 * mm, 44 * mm]))
    story.append(PageBreak())

    # ================= PAGE 7: MODULE 4B — SA COASTAL FABRIC & HARDWARE MATRIX =================
    story.append(make_section_bar("MODULE 4 — DURABILITY SPECIFICATIONS", "South African Coastal & High-UV Fabric, Lining & Hardware Matrix"))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "South African coastal towns (Arniston, Struisbaai, Hermanus, Paternoster, Garden Route, KZN Coast) and high-UV inland regions punish cheap "
        "soft furnishings. Use this specification table before buying fabric or signing off any supplier quote:", S_BODY
    ))

    spec_rows = [
        ["Blockout Curtain Lining", "Cheap 1-Pass Rigid Acrylic Foam Coating (cracks, sticks to glass in summer heat & peels into white flakes after 1 wash).", "Softened 3-Pass Woven/Silicone Blockout Lining (ideally fitted as a DETACHABLE lining on separate tape so housekeeping can wash/replace lining alone)."],
        ["Face Curtain Fabric", "100% unlined raw cotton/viscose on North/West windows (fades & sun-rots rapidly; shrinks 5%–8% on first wash).", "Solution-dyed polyester-linen blends (e.g., 70–85% poly / 15–30% linen): natural linen drape with high UV stability & minimal shrinkage."],
        ["Indoor Cushion & Chair Upholstery", "Lightweight Curtain Print (<12,000 Martindale rubs) used on guest chairs — splits at piped seams within 1 season.", ">=25,000 Martindale rubs (bedrooms) / >=35,000 rubs (lounges) with stain-guard finish & overlocked internal seam allowances."],
        ["Stoep / Poolside Cushions", "Standard indoor foam + brass/steel metal zips (zip corrodes solid in salt air within 4 months; foam traps mildew).", "UV-stabilised water-repellent outdoor acrylic/olefin + Heavy-Duty #5/#8 NYLON COIL Zips + breathable mesh base panel."],
        ["Curtain Hooks & Tracks", "Zinc/mild-steel wire hooks & steel curtain rods (leave permanent brown rust stains on damp curtain headers).", "Heavy-duty UV-stabilised Acetal/Nylon hooks + powder-coated aluminium tracks lubricated annually with dry silicone spray."],
        ["Sewing Thread", "Cheap domestic mercerised cotton thread (UV sunlight degrades cotton stitches on window hems in 12–18 months).", "Bonded / high-tenacity UV-resistant spun polyester thread throughout hems, headings, and Roman rod pockets."],
    ]
    story.append(styled_table(["Component", "WHAT FAILS EARLY (False Economy)", "WHAT TO SPECIFY (SA Hospitality Standard)"], spec_rows, [32 * mm, 71 * mm, 75 * mm]))
    story.append(PageBreak())

    # ================= PAGE 8: MODULE 5 — REPAIR VS RETROFIT VS REPLACE =================
    story.append(make_section_bar("MODULE 5 — COST CONTROL", "Repair vs Retrofit vs Replace: Saving 55%–65% Without Compromising Quality"))
    story.append(Spacer(1, 3 * mm))
    story.append(make_callout(
        "THE 10-SECOND 'SUN-EDGE TUG TEST' (DO THIS BEFORE ORDERING NEW CURTAINS!)",
        "Walk to the sun-facing leading edge of your existing curtain. Pinch the main face fabric (NOT the old lining) between both thumbs and give a firm, "
        "steady tug. <b>If it tears like dry paper</b>, UV sun-rot has broken the fibres — do NOT pay to re-line it; replace the curtain. "
        "<b>If the face fabric holds firm and crisp</b>, keep your curtains and simply retrofit a fresh detachable 3-pass blockout lining at ~40% of replacement cost!",
        bg=C_AMBER_BG, accent=C_OCHRE
    ))
    story.append(Spacer(1, 4 * mm))

    rr_rows = [
        ["Peeled / Cracked Lining, Face Fabric Strong", "RETROFIT Detachable 3-Pass Lining", "R1,200 – R2,400 / window", "R3,800 – R6,500 / window", "Saves ~60% + extends life 4–5 yrs"],
        ["Rusted Steel Hooks & Stained Top Edge", "REPAIR Header Tape + Fit Nylon Hooks", "R280 – R550 / pair", "R3,500+ / pair", "Saves ~85%; prevents wash tears"],
        ["Roman Blind Pulling Skew or Snapped Cord", "REPAIR Re-Cord + Fit Brass Guides & Cleat", "R350 – R650 / blind", "R1,600 – R2,800 / blind", "Saves ~75%; 48-hr off-site fix"],
        ["Store-Bought Curtains Too Long / Narrow", "UPGRADE Deep Mitred Hem + Join Widths", "R350 – R950 / window", "R3,500+ custom", "Gives custom drape on tight budget"],
        ["Burst Stoep / Scatter Cushion Zip", "REPAIR Heavy Nylon Coil Zip Replacement", "R120 – R220 / cover", "R450 – R850 / new cover", "Saves ~70%"],
        ["Face Fabric Fails Sun-Edge Tug Test / Short", "REPLACE Full Custom Lined Curtain", "N/A (False economy to fix)", "Full Replacement", "Avoids wasting labour on rotten cloth"],
    ]
    story.append(styled_table(["Symptom Observed in Room", "Smart Commercial Decision", "Typical Repair/Retrofit", "Full Replacement", "Financial Impact"], rr_rows, [44 * mm, 42 * mm, 30 * mm, 28 * mm, 34 * mm]))
    story.append(PageBreak())

    # ================= PAGE 9: MODULE 6A — BILINGUAL LAUNDRY ROOM WALL CARD =================
    story.append(make_section_bar("MODULE 6 — LAMINATE FOR LAUNDRY WALL", "Housekeeping Care Rules / Huishouding Gordyn- en Kussingsorg (EN / AF)"))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("<b>PRINT &amp; LAMINATE THIS PAGE ABOVE YOUR WASHING MACHINE.</b> One hot wash or tumble-dry cycle can shrink R15,000 of curtains in 45 minutes.", S_BODY))

    care_rows = [
        ["<b>1. REMOVE ALL HOOKS FIRST</b><br/><i>VERWYDER ALLE HAKE EERS</i>",
         "Count and remove EVERY plastic or metal hook and untie gathering cord knots (or place header in a mesh laundry bag) BEFORE putting curtains in water.",
         "Tel en verwyder ELKE haak voor die gordyn in die wasmasjien gaan. Een vergete haak skeur die hele gordyn oop tydens spin!"],
        ["<b>2. DETACHABLE BLOCKOUT LININGS</b><br/><i>AFNEEMBARE BLOKKEERVOERING</i>",
         "Unhook coated blockout linings and wash SEPARATELY on a cold (max 30°C) gentle cycle with mild liquid detergent. NEVER soak overnight or wring.",
         "Haak blokkeervoerings los en was APART op 'n KOUE (maks 30°C) sagte siklus. MOET NOOIT oornag week of uitwring nie — die laag sal vassit en afskilfer."],
        ["<b>3. ZERO TUMBLE DRYING!</b><br/><i>GEEN TUIMELDROËR NIE!</i>",
         "NEVER put curtains, blockout linings, or zipped cushion covers in a hot tumble dryer. Hang curtains damp back on the track or flat over two lines in shade.",
         "MOET NOOIT gordyne, blokkeervoerings of kussingsoortreksels in 'n warm tuimeldroër sit nie! Dit krimp dadelik en smelt die blokkeerlaag."],
        ["<b>4. IRONING &amp; STEAMING</b><br/><i>STRYK EN STOOM</i>",
         "Iron main fabric on cool/medium on the REVERSE side ONLY. NEVER touch a hot iron directly onto acrylic/3-pass blockout coating!",
         "Stryk slegs aan die AGTERKANT van gewone materiaal. MOET NOOIT 'n warm strykyster direk op die wit blokkeervoering sit nie!"],
        ["<b>5. CUSHION COVERS &amp; ZIPS</b><br/><i>KUSSINGSOORTREKSELS &amp; RITS</i>",
         "Turn covers inside-out and CLOSE the zip 90% before washing on 30°C gentle so zip teeth don't snag seams.",
         "Keer kussingsoortreksels binne-buite en maak die ritssluiter amper heeltemal TOE voor was sodat nate nie uitrafel nie."],
        ["<b>6. MONTHLY VACUUMING</b><br/><i>MAANDELIKSE STOFSUIG</i>",
         "Vacuum curtain headings, Roman blind folds, and chair piping monthly using the soft brush nozzle — salt dust eats fibres faster than sun.",
         "Stofsuig gordynkoppe en blindings maandeliks met die sagte borselkop om sout- en huisstof te verwyder."],
    ]
    story.append(styled_table(["RULE / REËL", "ENGLISH INSTRUCTION", "AFRIKAANSE INSTRUKSIE"], care_rows, [46 * mm, 66 * mm, 66 * mm]))
    story.append(PageBreak())

    # ================= PAGE 10: MODULE 6B — HOSPITALITY STAIN RESCUE GUIDE =================
    story.append(make_section_bar("MODULE 6 — SPOT-CLEANING MATRIX", "7 Common Guesthouse Soft-Furnishing Stains & Safe First Aid"))
    story.append(Spacer(1, 3 * mm))
    story.append(make_callout(
        "GOLDEN STAIN RULE: BLOT INWARD WITH COLD WATER — NEVER RUB HARD OR USE CHLORINE BLEACH!",
        "Rubbing bursts surface pile on upholstery fabrics and leaves a permanent pale halo. Always test any cleaner on an inside hem allowance first.",
        bg=C_RED_BG, accent=C_OCHRE
    ))
    story.append(Spacer(1, 4 * mm))

    stain_rows = [
        ["<b>1. Sunscreen &amp; Tanning Oil</b><br/><i>(Coastal Enemy #1)</i>", "Sprinkle cornflour/bicarbonate of soda immediately onto fresh oil mark for 20 mins to absorb oil -&gt; brush off -&gt; dab gently with 1 drop of clear dishwashing liquid in cool water -&gt; blot dry with white microfiber cloth."],
        ["<b>2. Red Wine</b>", "Blot immediately with dry paper towel (do not rub). Mist lightly with cold soda water + dab of clear dish soap; blot from outer edge inward until transfer stops."],
        ["<b>3. Coffee, Tea &amp; Rooibos</b>", "Rooibos sets fast in hot water! Blot with LUKEWARM water mixed with 1 tsp white spirit vinegar + 2 drops mild detergent; sponge clean with cold water."],
        ["<b>4. Braai Ash / Soot</b>", "DO NOT wet first (water turns dry ash into black ink!). Vacuum dry ash off completely without touching nozzle to cloth, then dab lightly with dry-cleaning sponge or mild foam."],
        ["<b>5. Rust Marks (Old Steel Hooks)</b>", "Remove the rusted steel hook immediately! Dab spot with fresh lemon juice + pinch of fine salt, leave 15 mins in indirect light, rinse thoroughly with cold water, and replace with coastal nylon hooks."],
        ["<b>6. Winter Condensation Mildew</b>", "Brush loose spores outdoors with a dry soft brush (never indoors!). Sponge with diluted white vinegar (1 part vinegar : 3 parts cold water) on washable poly-blends; if deep black mould penetrates lining, replace the lining."],
        ["<b>7. Make-up / Foundation</b>", "Gently lift excess with a blunt spoon edge; dab with micellar water or 1 drop of dishwashing liquid on a barely damp white cloth; blot dry."],
    ]
    story.append(styled_table(["Guesthouse Stain Type", "Safe Step-by-Step First-Aid Method"], stain_rows, [48 * mm, 130 * mm]))
    story.append(PageBreak())

    # ================= PAGE 11: MODULE 7A — MAINTENANCE LOG & QUOTE COMPARATOR =================
    story.append(make_section_bar("MODULE 7 — MANAGEMENT FORMS", "Seasonal Care Log & Apples-to-Apples Supplier Quote Comparison"))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("<b>Form A: Seasonal Textile Cleaning &amp; Maintenance Record</b> (Keep on file for TGCSA inspections &amp; property owners)", S_BODY))
    log_rows = [["", "", "", "", ""] for _ in range(5)]
    t_log = styled_table(["Date", "Room / Unit", "Item (Curtains / Linings / Blinds / Cushions)", "Action Taken (Washed / Re-lined / Siliconed / Repaired)", "Signed"], log_rows, [22 * mm, 26 * mm, 48 * mm, 62 * mm, 20 * mm])
    t_log.setStyle(TableStyle([("BOTTOMPADDING", (0, 1), (-1, -1), 10)]))
    story.append(t_log)
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("<b>Form B: Apples-to-Apples Curtain &amp; Blind Quotation Comparison Sheet</b> (Never compare bottom-line Rand price alone!)", S_BODY))
    qc_rows = [
        ["1. Number of Full Fabric Drops Quoted per Window", "", "", ""],
        ["2. True Sewn Fullness Ratio (Total Sewn Width ÷ Track Width — Target >=2.0x)", "", "", ""],
        ["3. Lining Spec (Cheap 1-Pass Acrylic vs Softened 3-Pass Coastal / Detachable?)", "", "", ""],
        ["4. Hardware Spec (Nylon/SS Coastal Hooks, Corded Track & Pull-Wands Included?)", "", "", ""],
        ["5. Inbound Courier, Site Measuring & Full Steamed Installation Included?", "", "", ""],
        ["6. Deposit Terms & Confirmed Completion Date", "", "", ""],
        ["7. TOTAL QUOTED PRICE (ZAR)", "R", "R", "R"],
    ]
    story.append(styled_table(["Specification Check (Exposes Hidden Shortcuts)", "Quote A", "Quote B", "Quote C"], qc_rows, [82 * mm, 32 * mm, 32 * mm, 32 * mm]))
    story.append(PageBreak())

    # ================= PAGE 12: MODULE 7B — ANNUAL ZAR BUDGET & VOUCHER =================
    story.append(make_section_bar("MODULE 7 — FINANCIAL PLANNING", "Annual Guesthouse Textile Maintenance Budget (ZAR) & Service Credit"))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "<b>The Smart Guesthouse Reserve Rule:</b> Instead of facing an unexpected R30,000 refurbishment shock every five years, set aside "
        "<b>R10 to R15 per occupied room-night</b> into a ring-fenced maintenance reserve. Example: A 6-room guesthouse at 55% occupancy "
        "(1,205 occupied room-nights/year × R12) builds <b>R14,460/year</b> automatically — funding 2 full room upgrades or 6 blockout retrofits every single year from cash flow!",
        S_BODY
    ))

    bud_rows = [
        ["Q1: Post-Summer Peak Repairs (Mid-Jan)", "Hook replacements, zip fixes, 1–2 urgent room lining retrofits", "R", "R"],
        ["Q2: Pre-28 Feb SARS Tax-Year-End Maintenance", "Like-for-like curtain re-lining, blind re-cording & cushion recovers", "R", "R"],
        ["Q3: Autumn/Winter Thermal & Damp Prep (May)", "Seasonal lining wash, track lubrication & winter draught curtains", "R", "R"],
        ["Q4: Pre-December Readiness (Oct)", "Spare pull-wands, fresh bed scatters & stoep cushion weatherproofing", "R", "R"],
        ["ANNUAL TOTAL TEXTILE MAINTENANCE SPEND", "Compare against (Occupied Room-Nights × R12 Reserve)", "R", "R"],
    ]
    t_bud = styled_table(["Seasonal Window", "Planned Rooms / Items", "Budget (ZAR)", "Actual (ZAR)"], bud_rows, [54 * mm, 70 * mm, 27 * mm, 27 * mm])
    t_bud.setStyle(TableStyle([("BOTTOMPADDING", (0, 1), (-1, -1), 8)]))
    story.append(t_bud)
    story.append(Spacer(1, 6 * mm))

    story.append(make_callout(
        "NEED PRACTICAL CURTAINS, ROMAN BLINDS OR COASTAL BLOCKOUT RETROFITS IN THE OVERBERG?",
        "<b>StitchCraft SA</b> (based in Bredasdorp, serving Napier, Arniston, Struisbaai, L'Agulhas &amp; the wider Overberg) manufactures, lines, "
        "alters, and repairs curtains, Roman blinds, and hospitality cushion covers to the exact coastal and TGCSA standards in this guide.<br/><br/>"
        "<b>YOUR R295 KIT BUYER REBATE:</b> Present your Paystack receipt when booking your first StitchCraft SA order of <b>R2,500 or more</b> "
        "and we will deduct <b>R295.00 in full</b> from your final completion balance.<br/>"
        "<b>Shared Thursday Coastal Route:</b> Book measurements or pick-ups in Arniston, Struisbaai, or L'Agulhas on our scheduled Thursday run to save individual call-out fees.<br/>"
        "<b>Direct WhatsApp (Ian — Bredasdorp):</b> <b>+27 67 296 5711</b> (send window photo + rough mm width &amp; drop).",
        bg=C_GREEN_BG, accent=C_SLATE
    ))

    doc.build(story, onFirstPage=header_footer_kit, onLaterPages=header_footer_kit)
    print(f"Saved {out_path}")


# ==============================================================================
# PDF 2: 2-PAGE FREE SAMPLE LEAD MAGNET (READY FOR COPY SHOP & WHATSAPP)
# ==============================================================================
def build_free_sample_pdf():
    out_path = "stitchcraft-sa/kit/Free_Sample_Overberg_Room_Textile_Audit.pdf"
    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=15 * mm, rightMargin=15 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title="The Overberg Guesthouse 15-Minute Room Textile Audit (Free Sample)",
        author="StitchCraft SA — Bredasdorp"
    )
    story = []
    story.append(make_section_bar(
        "FREE HOSPITALITY TOOL — STITCHCRAFT SA (BREDASDORP & OVERBERG)",
        "The Overberg Guesthouse 15-Minute Room Curtain & Soft-Furnishing Audit"
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "Under <b>Tourism Grading Council of South Africa (TGCSA)</b> accommodation rules, frayed, stained, unlined, or poorly closing curtains and damaged blinds "
        "score <b>0 points ('Unacceptable')</b> and quickly trigger guest sleep complaints about 05:15 summer light. Use this 15-minute room sheet post-January and pre-Spring:",
        S_BODY
    ))

    meta_t = Table([[
        Paragraph("<b>Property:</b> _________________________", S_TD),
        Paragraph("<b>Room / Unit:</b> _______________", S_TD),
        Paragraph("<b>Date:</b> ____/____/202__", S_TD),
    ]], colWidths=[74 * mm, 56 * mm, 50 * mm])
    meta_t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, C_BORDER), ("BACKGROUND", (0, 0), (-1, -1), C_CREAM), ("PADDING", (0, 0), (-1, -1), 5)]))
    story.append(meta_t)
    story.append(Spacer(1, 3 * mm))

    rows_p1 = [
        ["1", "Full Closure & Overlap: Curtains draw smoothly and overlap >=12cm in centre with zero peep-gaps.", "[  ]", "[  ]", "[  ]", ""],
        ["2", "05:15 Blockout Test: Close at midday — zero pinholes, peeled coating, or harsh side/top light bleed.", "[  ]", "[  ]", "[  ]", ""],
        ["3", "Ground-Floor Daytime Privacy: Voile sheer or dual blind allows daylight without guest exposure.", "[  ]", "[  ]", "[  ]", ""],
        ["4", "Hooks & Header Tape: Zero brown rust marks from steel hooks/eyelets; end corners crisp & level.", "[  ]", "[  ]", "[  ]", ""],
        ["5", "Sun-Edge & Bottom Hems: Tug sun-facing leading edge gently — zero sun-rot tearing or damp marks.", "[  ]", "[  ]", "[  ]", ""],
        ["6", "Tracks & Pull-Wands: Gliders run freely; pull-wands fitted so oily hands don't soil curtain edges.", "[  ]", "[  ]", "[  ]", ""],
        ["7", "Roman / Roller Blinds: Lift cords intact, folds stack level, and wall safety cleat firmly fixed.", "[  ]", "[  ]", "[  ]", ""],
        ["8", "Scatter Cushions & Chairs: Zips intact, covers fade/stain-free, and cushion inners plump.", "[  ]", "[  ]", "[  ]", ""],
        ["9", "Stoep / Patio Cushions: Non-corroding nylon coil zips working smoothly; zero winter mildew.", "[  ]", "[  ]", "[  ]", ""],
    ]
    t1 = styled_table(["#", "15-Minute Room Inspection Point", "Pass", "Soon", "Urgent", "Room Action / Width x Drop"], rows_p1, [8 * mm, 88 * mm, 12 * mm, 12 * mm, 14 * mm, 46 * mm])
    t1.setStyle(TableStyle([("BOTTOMPADDING", (0, 1), (-1, -1), 8)]))
    story.append(t1)
    story.append(Spacer(1, 3 * mm))
    story.append(make_callout(
        "REPAIR VS REPLACE RULE: SAVE ~60% WHEN MAIN FABRIC PASSES THE 'SUN-EDGE TUG TEST'",
        "If the front curtain fabric holds firm when gently tugged at the sun-edge, <b>do not throw your curtains away!</b> Retrofitting a detachable "
        "coastal 3-pass blockout lining and heavy-duty nylon hooks gives full light control and easy housekeeping washing at roughly 40% of new curtain cost.",
        bg=C_AMBER_BG, accent=C_OCHRE
    ))
    story.append(PageBreak())

    # Page 2 of Free Lead Magnet: Visual Measuring Guide + StitchCraft SA Contact Box
    story.append(make_section_bar(
        "QUICK MEASURING GUIDE & LOCAL OVERBERG SUPPORT",
        "Need a Fast Remote Quote? Measure Track Width & Drop in Millimetres"
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(draw_measurement_diagrams())
    story.append(Spacer(1, 4 * mm))
    story.append(draw_fullness_diagram())
    story.append(Spacer(1, 5 * mm))

    story.append(make_callout(
        "STITCHCRAFT SA — PRACTICAL CURTAINS, ROMAN BLINDS & HOSPITALITY SOFT FURNISHINGS (BREDASDORP)",
        "• <b>48-Hour Hospitality Emergency Repairs:</b> Burst cushion zips, dropped curtain hems, Roman blind re-cording &amp; coastal nylon hook upgrades.<br/>"
        "• <b>Detachable 3-Pass Blockout Retrofits &amp; Custom Curtains/Roman Blinds:</b> Built for Arniston, Struisbaai, L'Agulhas, Napier &amp; Bredasdorp conditions.<br/>"
        "• <b>Shared Thursday Coastal Route:</b> Book onto our scheduled Thursday morning coastal run for zero individual call-out fee.<br/>"
        "• <b>Want the Complete 12-Page Kit + Editable ZAR Spreadsheets &amp; Bilingual Laundry Wall Cards?</b> Ask Ian for <i>The Guesthouse Textile Management Kit</i> (R295 — 100% redeemable off your first StitchCraft SA order over R2,500!).<br/><br/>"
        "<b>Contact Ian (By Appointment, Bredasdorp):</b> WhatsApp Window Photo + Width/Drop to <b>+27 67 296 5711</b>",
        bg=C_ICE, accent=C_SLATE
    ))

    doc.build(story)
    print(f"Saved {out_path}")


# ==============================================================================
# PDF 3: STITCHCRAFT SA DAY-1 COMMERCIAL & LEGAL TOOLKIT
# ==============================================================================
def build_commercial_toolkit_pdf():
    out_path = "stitchcraft-sa/operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf"
    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="StitchCraft SA — Day-1 Commercial Rate Card, Legal Terms & B2B Proposals",
        author="StitchCraft SA — Bredasdorp"
    )
    story = []

    # Page 1: 2026/27 Standard Rate Card
    story.append(make_section_bar(
        "TOOL 1 — OWNER BENCH & WHATSAPP CATALOGUE RATE CARD (ZAR)",
        "StitchCraft SA — 2026/2027 Service Pricing & Minimum Charge Schedule"
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "<b>Commercial Discipline Rule:</b> Minimum workshop job charge = <b>R120.00</b>. All custom/sourced materials carry a <b>15% procurement &amp; cutting-risk margin</b> "
        "and require a <b>100% Materials + Courier + 50% Labour deposit</b> prior to ordering or cutting.", S_BODY
    ))

    rate_rows = [
        ["1. Ready-Made Curtain Hemming (Unlined)", "R130 – R160 / standard drop", "0.6 – 0.75 hrs", "R200/hr", "Includes squaring, deep double hem & steam press"],
        ["2. Ready-Made Curtain Hemming (Lined / Eyelet)", "R190 – R240 / standard drop", "0.9 – 1.1 hrs", "R220/hr", "Separate face & lining hems so curtain never bags"],
        ["3. Detachable 3-Pass Blockout Lining Retrofit", "R220 – R280 labour/drop + lining", "1.0 – 1.25 hrs/drop", "R220/hr", "Includes separate pocket tape + coastal nylon hooks"],
        ["4. Custom Taped / Wave Curtains (CMT Labour)", "R260 – R340 labour / drop", "1.2 – 1.5 hrs/drop", "R220/hr", "Mitred weighted corners; add +20% for pattern match"],
        ["5. Custom Pinch-Pleat Curtains (CMT Labour)", "R360 – R460 labour / drop", "1.5 – 1.9 hrs/drop", "R240/hr", "Hand-spaced buckram pleats for 4-star hospitality"],
        ["6. Custom Lined Roman Blind (CMT + Kit)", "R950 – R1,450 labour + headrail kit", "4.0 – 6.0 hrs", "R240/hr", "Level rod pockets, 3-pass lining, nylon cord & cleat"],
        ["7. Roman Blind Re-Cording & Safety Upgrade", "R350 – R580 / blind", "1.5 – 2.2 hrs", "R240/hr", "New UV braided cord, guide rings & wall safety cleat"],
        ["8. Zipped Scatter Cushion Cover (45–55cm)", "R180 – R240 labour/cover + zip", "0.8 – 1.0 hrs", "R220/hr", "Overlocked seams + heavy nylon zip (+R60 piped)"],
        ["9. Bench / Stoep Box Cushion Cover (Zipped)", "R480 – R850 labour/cover + zip", "2.2 – 3.8 hrs", "R220/hr", "Gusseted box corners + #8 coastal nylon coil zip"],
        ["10. 48-Hr Hospitality Emergency Repair Slot", "R250 minimum (R240/hr)", "1.0+ hrs", "R240/hr", "Priority turnaround between guest check-outs"],
        ["11. Structured Clothing Alterations (Tue/Fri Slots)", "From R120 min (e.g. Hem R120, Zip R160)", "0.5 – 0.8 hrs", "R200/hr", "Batch appointment drop-off only; cap <=25% of week"],
    ]
    story.append(styled_table(["Service Line", "Guide Client Labour Price (ZAR)", "Bench Time", "Target Rate", "Technical Standard Included"], rate_rows, [48 * mm, 38 * mm, 22 * mm, 18 * mm, 52 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(make_callout(
        "TRAVEL & CALL-OUT ZONES (ANCHORED TO OFFICIAL SARS R4.95/KM RATE FROM 1 MARCH 2026)",
        "• <b>Zone 0 — Bredasdorp Town:</b> R0 on orders &gt;=R800 (or client workshop drop-off by appointment).<br/>"
        "• <b>Zone 1 — Shared Thursday Coastal Route (Arniston, Struisbaai, L'Agulhas):</b> R0 measure call-out / R75 split delivery share when booked onto Thursday's run.<br/>"
        "• <b>Dedicated Single-Client Out-of-Town Trip:</b> Billed transparently at R4.95/km return (Napier R160 | Arniston R240 | Struisbaai R295 | L'Agulhas R345) — 100% credited off orders &gt;=R3,500.",
        bg=C_ICE, accent=C_SLATE
    ))
    story.append(PageBreak())

    # Page 2: Standard Quotation Terms, CMT Disclaimer & POPIA Form 4 Template
    story.append(make_section_bar(
        "TOOL 2 — LEGAL RISK PROTECTION & POPIA SECTION 69 COMPLIANCE",
        "Quotation Terms, Customer's Own Material (CMT) Clause & POPIA Consent"
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("<b>A. Copy-Paste Terms for Every Quotation &amp; Job Card</b> (Protects StitchCraft SA under the SA Consumer Protection Act)", S_H2))
    terms_rows = [
        ["1. Validity & Stock", "Quotations remain valid for 14 calendar days. Fabric and hardware availability are subject to supplier roll stock at the date deposit clears."],
        ["2. Deposit Gate", "Orders are confirmed upon cleared EFT payment of 100% of sourced materials/courier/consumables PLUS 50% of manufacturing labour. Custom-cut fabrics are non-refundable once cut."],
        ["3. Final Payment", "The remaining 50% labour balance is payable via Instant EFT or Cash upon collection or completion of on-site installation. Uncollected items remain workshop security until paid in full."],
        ["4. Measurements", "Where StitchCraft SA conducts the site measure, we stand behind the fit 100%. Where items are manufactured strictly to client-supplied measurements without a site visit, alterations for size errors are billed at standard bench rates."],
        ["5. Customer's Own Material (CMT)", "Client-supplied fabrics and retail ready-made curtains are inspected together at drop-off. StitchCraft SA exercises full care but cannot warrant pre-existing sun-rot, weaving flaws, off-grain printed patterns, dye-lot variations, or post-wash shrinkage on client-supplied textiles."],
        ["6. Workmanship Promise", "Any genuine stitching or fitting snag reported within 14 days of handover is rectified promptly at R0 charge."],
        ["7. EFT Payment Details", "Account: StitchCraft SA | Bank: Bank Zero Mutual Bank | Type: Cheque Account | Acc No: 80204404903 | Branch Code: 888000 | Ref: Quote # (WhatsApp POP to +27 67 296 5711)."],
    ]
    story.append(styled_table(["Clause", "Standard Commercial Wording"], terms_rows, [38 * mm, 140 * mm]))
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph("<b>B. POPIA Section 69 (Form 4 — April 2025 Amended) Single Electronic Consent Request</b>", S_H2))
    story.append(Paragraph(
        "Use this ONLY if approaching a hospitality business electronically for the first time (never send a second message if unanswered — walk in on Thursday instead!):", S_SMALL
    ))
    story.append(make_callout(
        "LAWFUL ONE-TIME CONSENT REQUEST TEMPLATE (EMAIL / WHATSAPP)",
        "Good day [Owner/Manager Name],<br/>"
        "<b>1. Who we are:</b> Ian from StitchCraft SA, an owner-operated curtain, Roman blind, and soft-furnishings workshop in Bredasdorp.<br/>"
        "<b>2. Source of details:</b> We noted [Establishment Name]'s public business listing on the Cape Agulhas Tourism accommodation directory.<br/>"
        "<b>3. Purpose of request (POPIA Regulation 6 / Form 4):</b> May we send you our free 2-page <i>Overberg Guesthouse Room Textile Checklist</i> and occasional "
        "seasonal workshop availability notices (max 1 message per quarter) via [WhatsApp / Email]?<br/>"
        "• Reply <b>YES</b> to opt in (you may opt out free of charge anytime by replying STOP), or reply <b>NO</b> / ignore this note and we will not message you again.<br/>"
        "Warm regards, Ian — StitchCraft SA, Bredasdorp | WhatsApp: +27 67 296 5711",
        bg=C_CREAM, accent=C_OCHRE
    ))
    story.append(PageBreak())

    # Page 3: 1-Page Holiday-Letting Agency Preferred Partner Proposal
    story.append(make_section_bar(
        "TOOL 3 — B2B MULTIPLIER PROPOSAL (PRINT & HAND TO LETTING MANAGERS)",
        "1-Page Preferred Textile Maintenance Partner Proposal for Letting Agencies"
    ))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("<b>Prepared for:</b> Holiday-Home &amp; Property Management Agencies in Struisbaai, Arniston &amp; L'Agulhas", S_BODY))
    story.append(Paragraph("<b>From:</b> Ian — StitchCraft SA, Bredasdorp (Curtains, Coastal Blockout Linings, Roman Blinds &amp; Soft Furnishings)", S_BODY))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(
        "Managing 20+ coastal holiday homes means absentee homeowners in Cape Town or Gauteng rely on your team whenever curtains sun-rot, "
        "steel hooks rust, Roman blind cords snap, or stoep cushion zips burst between guest bookings. Calling Hermanus contractors incurs slow lead times "
        "and steep call-out fees. <b>StitchCraft SA</b> offers your agency a zero-retainer, zero-headache local solution:", S_BODY
    ))

    sla_rows = [
        ["1. Priority 48-Hour Repair Turnaround", "Burst cushion zips, dropped curtain hems, pulled header tapes, and Roman blind re-cording turned around within 48 hours between guest check-outs."],
        ["2. Shared Thursday Coastal Route (No Call-Out Shock)", "Scheduled Thursday morning pick-ups, window measures, and re-hanging across Arniston, Struisbaai, and L'Agulhas without penalising owners with solo call-out fees."],
        ["3. Absentee-Owner Quote & Photo Pack (24h)", "Clean, separate PDF quote per house + before/after WhatsApp photos you can forward directly to your homeowner for effortless approval."],
        ["4. Coastal-Grade Specification Standard", "We fit heavy-duty non-rusting nylon hooks, UV-bonded polyester thread, #8 nylon coil stoep zips, and washable 3-pass blockout linings."],
        ["5. Complimentary Annual Agency Inventory Sheet", "Your inspection team receives complimentary copies of our Overberg Room Curtain & Soft-Furnishing Audit Sheet + 5% trade discount (or R0 rush surcharge) on agency-referred jobs."],
    ]
    story.append(styled_table(["Partner Benefit", "How It Saves Your Team Admin & Protects Guest Reviews"], sla_rows, [56 * mm, 122 * mm]))
    story.append(Spacer(1, 5 * mm))
    story.append(make_callout(
        "ZERO-RISK TRIAL STEP: GIVE US YOUR NEXT AWKWARD REPAIR",
        "No contract or retainer required. Next time your housekeepers spot a torn curtain header, jammed Roman blind, or broken patio cushion zip, "
        "WhatsApp a photo to Ian on <b>+27 67 296 5711</b> before Wednesday 16:00 and test our Thursday coastal turnaround firsthand.",
        bg=C_GREEN_BG, accent=C_SLATE
    ))
    story.append(PageBreak())

    # Page 4: Dual-Up Print-Ready A5 Leave-Behind Flyer (Cut in Half at Copy Shop!)
    story.append(Spacer(1, 6 * mm))
    for card_num in (1, 2):
        card = Table([[Paragraph(
            "<font color='#1E3A4C' size='13'><b>STITCHCRAFT SA — BREDASDORP &amp; OVERBERG</b></font><br/>"
            "<font color='#B86B35' size='9.5'><b>Practical Curtains • Coastal Blockout Linings • Roman Blinds • Cushion Covers</b></font><br/><br/>"
            "• <b>Custom Curtains &amp; Roman Blinds:</b> Accurately measured &amp; sewn for Overberg sun and salt air.<br/>"
            "• <b>Detachable 3-Pass Blockout Retrofits:</b> Stop 05:15 summer glare using your existing curtains (save ~60% vs new!).<br/>"
            "• <b>Store-Bought Curtain Upgrades:</b> Neat hemming, width-joining &amp; lining for standard retail curtains.<br/>"
            "• <b>Cushion Covers &amp; 48-Hr Guesthouse Repairs:</b> Indoor scatters, stoep nylon zips, blind re-cording &amp; alterations.<br/><br/>"
            "<b>By Appointment in Bredasdorp + Weekly Shared Thursday Route (Arniston • Struisbaai • L'Agulhas) &amp; Napier</b><br/>"
            "<b>WhatsApp Ian (Photo + Window Width):</b> <b>+27 67 296 5711</b> &nbsp;|&nbsp; <i>Clear written quotes. Ready when promised.</i>",
            ParagraphStyle(f"Card{card_num}", fontName="Helvetica", fontSize=9.2, leading=14.5, textColor=C_TEXT)
        )]], colWidths=[CONTENT_W])
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), C_CREAM),
            ("BOX", (0, 0), (-1, -1), 1.5, C_SLATE),
            ("LINEABOVE", (0, 0), (-1, 0), 4, C_OCHRE),
            ("PADDING", (0, 0), (-1, -1), 16),
        ]))
        story.append(card)
        if card_num == 1:
            story.append(Spacer(1, 14 * mm))
            story.append(Paragraph("- - - - - - - - - - - - - - - - - - - - - - - - - - CUT HERE (A5 CENTRE LINE — 2 CARDS PER A4) - - - - - - - - - - - - - - - - - - - - - - - - - -", S_SMALL))
            story.append(Spacer(1, 14 * mm))

    def header_footer_ops(canvas, doc_obj):
        if doc_obj.page == 4:
            return  # Keep Dual-Up A5 Flyer page completely clean for guillotining!
        canvas.saveState()
        canvas.setStrokeColor(C_BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(16 * mm, PAGE_H - 12 * mm, PAGE_W - 16 * mm, PAGE_H - 12 * mm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(C_SLATE)
        canvas.drawString(16 * mm, PAGE_H - 10 * mm, "STITCHCRAFT SA — DAY-1 COMMERCIAL, LEGAL & B2B TOOLKIT")
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(C_MUTED)
        canvas.drawRightString(PAGE_W - 16 * mm, PAGE_H - 10 * mm, "Bredasdorp & Overberg | Currency: ZAR")
        canvas.line(16 * mm, 12 * mm, PAGE_W - 16 * mm, 12 * mm)
        canvas.drawString(16 * mm, 8 * mm, "StitchCraft SA Owner Operating Pack | Non-VAT Vendor Baseline")
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.drawRightString(PAGE_W - 16 * mm, 8 * mm, f"Page {doc_obj.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=header_footer_ops, onLaterPages=header_footer_ops)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    build_paid_kit_pdf()
    build_free_sample_pdf()
    build_commercial_toolkit_pdf()

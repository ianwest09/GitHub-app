#!/usr/bin/env python3
"""
Builds the two formula-driven Excel (.xlsx) workbooks for StitchCraft SA:
1. stitchcraft-sa/kit/Guesthouse_Textile_Management_Workbook_ZAR.xlsx (Customer-facing digital product)
2. stitchcraft-sa/operations/StitchCraft_SA_Master_Operations_System.xlsx (Internal owner operating system)
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

os.makedirs("stitchcraft-sa/kit", exist_ok=True)
os.makedirs("stitchcraft-sa/operations", exist_ok=True)

# Brand Palette — Coastal Agulhas Slate & Warm Fynbos Ochre
SLATE_DARK = "1E3A4C"
SLATE_MED = "2E556E"
OCHRE = "B86B35"
CREAM = "F8F6F1"
LIGHT_BLUE = "EAF1F5"
ALERT_RED = "FADBD8"
OK_GREEN = "D4EFDF"
WARN_AMBER = "FCF3CF"
WHITE = "FFFFFF"
BORDER_GREY = "CBD5E1"

thin_side = Side(border_style="thin", color=BORDER_GREY)
med_bottom = Side(border_style="medium", color=SLATE_DARK)
CELL_BORDER = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
TOTAL_BORDER = Border(top=thin_side, bottom=med_bottom, left=thin_side, right=thin_side)

FONT_TITLE = Font(name="Calibri", size=15, bold=True, color=WHITE)
FONT_SUBTITLE = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
FONT_SECTION = Font(name="Calibri", size=11, bold=True, color=SLATE_DARK)
FONT_HEADER = Font(name="Calibri", size=10, bold=True, color=WHITE)
FONT_BODY = Font(name="Calibri", size=10, color="1E293B")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="1E293B")
FONT_INPUT = Font(name="Calibri", size=10, bold=True, color="0F4C81")

FILL_BANNER = PatternFill("solid", fgColor=SLATE_DARK)
FILL_SUBBANNER = PatternFill("solid", fgColor=SLATE_MED)
FILL_OCHRE = PatternFill("solid", fgColor=OCHRE)
FILL_SECTION = PatternFill("solid", fgColor=LIGHT_BLUE)
FILL_ALT = PatternFill("solid", fgColor=CREAM)
FILL_INPUT = PatternFill("solid", fgColor="FEF9E7")
FILL_GREEN = PatternFill("solid", fgColor=OK_GREEN)
FILL_AMBER = PatternFill("solid", fgColor=WARN_AMBER)

ZAR_FMT = '"R" #,##0.00'
ZAR_INT = '"R" #,##0'
PCT_FMT = '0.0%'


def add_banner(ws, title, subtitle, max_col):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(1, 1, title)
    c1.font = FONT_TITLE
    c1.fill = FILL_BANNER
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    c2 = ws.cell(2, 1, subtitle)
    c2.font = FONT_SUBTITLE
    c2.fill = FILL_SUBBANNER
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def style_headers(ws, row_idx, headers, widths):
    ws.row_dimensions[row_idx].height = 26
    for idx, (h, w) in enumerate(zip(headers, widths), start=1):
        cell = ws.cell(row_idx, idx, h)
        cell.font = FONT_HEADER
        cell.fill = FILL_BANNER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER
        ws.column_dimensions[get_column_letter(idx)].width = w


# ==============================================================================
# WORKBOOK 1: THE GUESTHOUSE TEXTILE MANAGEMENT WORKBOOK (ZAR)
# ==============================================================================
def build_guesthouse_kit_workbook():
    wb = Workbook()

    # --- TAB 1: ROOM TEXTILE ASSET REGISTER ---
    ws1 = wb.active
    ws1.title = "1_Room_Asset_Register"
    headers1 = [
        "Item ID", "Room / Unit Name", "Window / Area", "Aspect (UV Risk)",
        "Treatment Type", "Track / Rod Type", "Track Width (mm)", "Finished Drop (mm)",
        "Heading & Fullness", "Face Fabric & Code", "Lining Spec", "Hardware Spec",
        "Install Year", "Est. Lifespan (Yrs)", "Next Replace Year", "Replacement Est. (ZAR)"
    ]
    widths1 = [10, 18, 18, 15, 18, 18, 15, 15, 18, 22, 22, 18, 12, 14, 15, 18]
    add_banner(
        ws1,
        "THE GUESTHOUSE TEXTILE MANAGEMENT KIT — ROOM WINDOW & SOFT-FURNISHING REGISTER",
        "South African Hospitality Edition | Record exact specs once so housekeeping, repairs & replacements never require re-measuring.",
        len(headers1)
    )
    style_headers(ws1, 4, headers1, widths1)
    ws1.freeze_panes = "A5"

    sample_rows1 = [
        ["RM1-W1", "Room 1 (Sea View)", "Sliding Patio Door", "North-West (High UV)", "Lined Curtains", "Double Alu Track + Cord", 2800, 2210, "Woven Tape (2.0x)", "Hertex Linen Blend - Dune", "Detachable 3-Pass Blockout", "Coastal Nylon Hooks", 2024, 6, "=M5+N5", 6400],
        ["RM1-W2", "Room 1 (Sea View)", "En-Suite Bathroom", "South (Salt Mist)", "Roman Blind", "Velcro Alu Headrail", 880, 1150, "Stacked Roman", "Moisture-Guard Polycotton", "Bonded 3-Pass Lining", "Nylon Cord + Wall Cleat", 2023, 5, "=M6+N6", 1850],
        ["RM1-C1", "Room 1 (Sea View)", "King Bed Scatters (x3)", "Indoor", "Piped Cushion Covers", "Heavy Nylon Coil Zip", 500, 500, "Knife-Edge Piped", "Upholstery Weave 30k Rub", "Overlocked Seams", "55x55cm Feather-Feel Inner", 2025, 4, "=M7+N7", 1050],
        ["RM2-W1", "Room 2 (Courtyard)", "Bedroom Window", "East (05:15 Sun + Ground)", "Dual Sheer + Curtain", "Double Track + Wand", 1850, 2180, "Pinch Pleat (2.2x)", "Stuart Graham Textured Plain", "3-Pass Woven + Voile Sheer", "Nylon Hooks + Pull Wand", 2022, 6, "=M8+N8", 4600],
    ]
    for r_offset, row_vals in enumerate(sample_rows1, start=5):
        ws1.row_dimensions[r_offset].height = 22
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws1.cell(r_offset, c_idx, val)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if r_offset % 2 == 0:
                cell.fill = FILL_ALT
            if c_idx == 16:
                cell.number_format = ZAR_INT
            elif c_idx in (7, 8, 13, 14, 15):
                cell.alignment = Alignment(horizontal="center", vertical="center")
    # Blank input rows 9..24
    for r in range(9, 25):
        ws1.row_dimensions[r].height = 20
        for c in range(1, len(headers1) + 1):
            cell = ws1.cell(r, c, f"=M{r}+N{r}" if c == 15 else None)
            if c == 15:
                cell.value = f'=IF(M{r}="","",M{r}+N{r})'
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if c == 16:
                cell.number_format = ZAR_INT

    tot_r = 25
    ws1.cell(tot_r, 15, "TOTAL ASSET VALUE:").font = FONT_BOLD
    tot_cell = ws1.cell(tot_r, 16, "=SUM(P5:P24)")
    tot_cell.font = FONT_BOLD
    tot_cell.number_format = ZAR_FMT
    tot_cell.fill = FILL_SECTION
    tot_cell.border = TOTAL_BORDER

    # --- TAB 2: INSPECTION & REPAIR-VS-REPLACE SCORER ---
    ws2 = wb.create_sheet("2_Inspection_Repair_Scorer")
    headers2 = [
        "Room / Unit", "Item Inspected", "Face Fabric Intact? (Y/N)",
        "Closure & Overlap Score (1-5)", "Blockout Light-Seal Score (1-5)",
        "Hooks / Track / Cord Score (1-5)", "Stains / Fraying / Mould? (Y/N)",
        "TGCSA Grading Risk", "Overall Avg Score", "Recommended Commercial Action",
        "Est. Repair/Retrofit Cost (ZAR)", "Est. Full Replace Cost (ZAR)", "Immediate Cash Saved (ZAR)"
    ]
    widths2 = [16, 22, 16, 16, 16, 16, 18, 22, 14, 30, 18, 18, 18]
    add_banner(
        ws2,
        "ROOM-BY-ROOM CONDITION SCORER & TGCSA GRADING RISK CHECKER",
        "Score 1 (Poor) to 5 (Excellent). Any Stain/Fraying = Automatic TGCSA 0-Point Alert! Retrofitting linings saves 55%-65% when face fabric is intact.",
        len(headers2)
    )
    style_headers(ws2, 4, headers2, widths2)
    ws2.freeze_panes = "A5"

    sample_rows2 = [
        ["Room 1", "Main Patio Curtains", "Y", 5, 2, 3, "N", 1650, 6400],
        ["Room 2", "Courtyard Curtains", "N", 2, 2, 2, "Y", 0, 4600],
        ["Room 3", "Stoep Bench Cushions", "Y", 4, 5, 2, "N", 480, 2200],
        ["Unit 4", "Kitchen Roman Blind", "Y", 4, 4, 2, "N", 420, 1850],
    ]
    for idx, sr in enumerate(sample_rows2, start=5):
        r = idx
        ws2.row_dimensions[r].height = 24
        ws2.cell(r, 1, sr[0])
        ws2.cell(r, 2, sr[1])
        ws2.cell(r, 3, sr[2]).alignment = Alignment(horizontal="center")
        ws2.cell(r, 4, sr[3]).alignment = Alignment(horizontal="center")
        ws2.cell(r, 5, sr[4]).alignment = Alignment(horizontal="center")
        ws2.cell(r, 6, sr[5]).alignment = Alignment(horizontal="center")
        ws2.cell(r, 7, sr[6]).alignment = Alignment(horizontal="center")
        ws2.cell(r, 8, f'=IF(G{r}="Y","HIGH: 0-Pt Unacceptable",IF(MIN(D{r}:F{r})<=2,"MEDIUM: Point Deduction","LOW: Grading Ready"))')
        ws2.cell(r, 9, f"=ROUND(AVERAGE(D{r}:F{r}),1)").alignment = Alignment(horizontal="center")
        ws2.cell(
            r, 10,
            f'=IF(C{r}="N","REPLACE FULL ITEM (Sun-Rot/Torn)",IF(E{r}<=2,"RETROFIT 3-PASS BLOCKOUT LINING",IF(F{r}<=2,"REPAIR HARDWARE / CORD / ZIP","ROUTINE CARE ONLY")))'
        )
        ws2.cell(r, 11, sr[7]).number_format = ZAR_FMT
        ws2.cell(r, 12, sr[8]).number_format = ZAR_FMT
        ws2.cell(r, 13, f'=IF(C{r}="Y",L{r}-K{r},0)').number_format = ZAR_FMT
        for c in range(1, 14):
            ws2.cell(r, c).font = FONT_BODY
            ws2.cell(r, c).border = CELL_BORDER

    for r in range(9, 21):
        ws2.row_dimensions[r].height = 22
        for c in range(1, 14):
            cell = ws2.cell(r, c)
            cell.border = CELL_BORDER
            cell.font = FONT_BODY
        ws2.cell(r, 8, f'=IF(A{r}="","",IF(G{r}="Y","HIGH: 0-Pt Unacceptable",IF(MIN(D{r}:F{r})<=2,"MEDIUM: Point Deduction","LOW: Grading Ready")))')
        ws2.cell(r, 9, f'=IF(A{r}="","",ROUND(AVERAGE(D{r}:F{r}),1))')
        ws2.cell(r, 10, f'=IF(A{r}="","",IF(C{r}="N","REPLACE FULL ITEM (Sun-Rot/Torn)",IF(E{r}<=2,"RETROFIT 3-PASS BLOCKOUT LINING",IF(F{r}<=2,"REPAIR HARDWARE / CORD / ZIP","ROUTINE CARE ONLY"))))')
        ws2.cell(r, 11).number_format = ZAR_FMT
        ws2.cell(r, 12).number_format = ZAR_FMT
        ws2.cell(r, 13, f'=IF(A{r}="","",IF(C{r}="Y",L{r}-K{r},0))').number_format = ZAR_FMT

    ws2.cell(21, 10, "TOTAL BUDGETED VS SAVED:").font = FONT_BOLD
    for col_i, let in [(11, "K"), (12, "L"), (13, "M")]:
        tc = ws2.cell(21, col_i, f"=SUM({let}5:{let}20)")
        tc.font = FONT_BOLD
        tc.number_format = ZAR_FMT
        tc.fill = FILL_SECTION
        tc.border = TOTAL_BORDER

    # --- TAB 3: QUOTE FULLNESS & APPLES-TO-APPLES COMPARATOR ---
    ws3 = wb.create_sheet("3_Quote_Fullness_Comparator")
    headers3 = [
        "Supplier / Maker Name", "Window / Room", "Track Width (mm)",
        "Number of Fabric Drops Quoted", "Usable Fabric Width per Drop (mm)",
        "Total Sewn Width (mm)", "True Fullness Ratio", "Fullness Verdict (TGCSA >=2.0x)",
        "Lining Type Specified", "Coastal Nylon/SS Hardware?", "Total Quote (ZAR)", "Cost per True Sewn Metre (ZAR)"
    ]
    widths3 = [22, 18, 16, 16, 18, 16, 16, 26, 22, 18, 18, 20]
    add_banner(
        ws3,
        "APPLES-TO-APPLES CURTAIN QUOTE & FULLNESS COMPARATOR",
        "Exposes 'cheap' quotes that secretly cut 3 drops instead of 4 (leaving skimpy 1.4x curtains that fail to close or block light).",
        len(headers3)
    )
    style_headers(ws3, 4, headers3, widths3)
    ws3.freeze_panes = "A5"

    comp_samples = [
        ["Cheap Generic Quote", "Room 1 Patio (2.8m)", 2800, 3, 1370, "1-Pass Rigid Acrylic", "No (Mild Steel)", 4950],
        ["StitchCraft SA (Bredasdorp)", "Room 1 Patio (2.8m)", 2800, 4, 1370, "3-Pass Softened Coastal", "Yes (Nylon + Wand)", 5890],
        ["Out-of-Town Showroom", "Room 1 Patio (2.8m)", 2800, 4, 1370, "3-Pass Woven Blockout", "Yes (+R950 Call-out)", 8450],
    ]
    for idx, cs in enumerate(comp_samples, start=5):
        ws3.row_dimensions[idx].height = 24
        ws3.cell(idx, 1, cs[0])
        ws3.cell(idx, 2, cs[1])
        ws3.cell(idx, 3, cs[2]).alignment = Alignment(horizontal="center")
        ws3.cell(idx, 4, cs[3]).alignment = Alignment(horizontal="center")
        ws3.cell(idx, 5, cs[4]).alignment = Alignment(horizontal="center")
        ws3.cell(idx, 6, f"=D{idx}*E{idx}").alignment = Alignment(horizontal="center")
        c_ratio = ws3.cell(idx, 7, f"=ROUND(F{idx}/C{idx},2)")
        c_ratio.alignment = Alignment(horizontal="center")
        c_ratio.font = FONT_BOLD
        ws3.cell(idx, 8, f'=IF(G{idx}<1.8,"FAIL: Skimpy (<1.8x) - Gaps!",IF(G{idx}<2.0,"BORDERLINE (1.8x-1.99x)","PASS: Hospitality Fullness (>=2.0x)"))')
        ws3.cell(idx, 9, cs[5])
        ws3.cell(idx, 10, cs[6]).alignment = Alignment(horizontal="center")
        ws3.cell(idx, 11, cs[7]).number_format = ZAR_FMT
        ws3.cell(idx, 12, f"=K{idx}/(F{idx}/1000)").number_format = ZAR_FMT
        for c in range(1, 13):
            ws3.cell(idx, c).border = CELL_BORDER
            if c != 7:
                ws3.cell(idx, c).font = FONT_BODY

    # --- TAB 4: ANNUAL ZAR MAINTENANCE & TAX-YEAR-END BUDGET ---
    ws4 = wb.create_sheet("4_Annual_ZAR_Budget")
    add_banner(
        ws4,
        "ANNUAL GUESTHOUSE TEXTILE MAINTENANCE & REPLACEMENT BUDGET (ZAR)",
        "Plan cash flow smoothly using Occupied Room-Night Reserves & South Africa's 28 February Tax-Year-End Repair Window.",
        7
    )
    ws4.cell(4, 1, "STEP 1: PROPERTY ROOM-NIGHT TEXTILE RESERVE CALCULATOR").font = FONT_SECTION
    params = [
        ("Number of Guest Rooms / Self-Catering Units", 6, "0"),
        ("Average Annual Occupancy (%)", 0.55, PCT_FMT),
        ("Total Occupied Room-Nights per Year", "=B5*365*B6", "#,##0"),
        ("Recommended Soft-Furnishing Reserve per Occupied Night (R10 - R15)", 12.00, ZAR_FMT),
        ("ANNUAL SELF-FUNDED TEXTILE MAINTENANCE RESERVE (ZAR)", "=B7*B8", ZAR_FMT),
    ]
    for offset, (lbl, val, fmt) in enumerate(params, start=5):
        ws4.row_dimensions[offset].height = 22
        c_lbl = ws4.cell(offset, 1, lbl)
        c_val = ws4.cell(offset, 2, val)
        c_lbl.font = FONT_BOLD if offset == 9 else FONT_BODY
        c_val.font = FONT_BOLD if offset == 9 else FONT_INPUT
        c_val.number_format = fmt
        c_lbl.border = CELL_BORDER
        c_val.border = CELL_BORDER
        c_val.fill = FILL_GREEN if offset == 9 else FILL_INPUT

    headers4 = [
        "Seasonal Maintenance Quarter", "Target Month", "Planned Work Description",
        "Category (Repair vs Capital Upgrade)", "Priority", "Budgeted ZAR", "Actual Spend ZAR"
    ]
    widths4 = [34, 16, 36, 28, 14, 18, 18]
    style_headers(ws4, 11, headers4, widths4)
    budget_rows = [
        ["Q1: Post-Summer Peak Turnover", "Mid-January", "Replace rusted coastal hooks, zip repairs & 2x room blockout retrofits", "Deductible Repair & Maintenance", "Critical", 4800, 0],
        ["Q2: Pre-SARS Tax Year-End Window", "February (Pre-28 Feb)", "Re-cord 2x Roman blinds + recover sun-faded stoep cushions", "Deductible Repair & Maintenance", "High", 3900, 0],
        ["Q3: Winter Moisture & Thermal Check", "May / June", "Dry-clean/wash detachable linings + add thermal interlining Room 4", "Maintenance / Upgrade", "Medium", 3200, 0],
        ["Q4: Pre-December Readiness Check", "October", "Full 15-min room audit, spare pull-wands & fresh bed scatters", "Preventive Readiness", "High", 2500, 0],
    ]
    for idx, br in enumerate(budget_rows, start=12):
        ws4.row_dimensions[idx].height = 24
        for c_i, v in enumerate(br, start=1):
            cell = ws4.cell(idx, c_i, v)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if c_i in (6, 7):
                cell.number_format = ZAR_FMT
    ws4.cell(16, 5, "ANNUAL TOTAL:").font = FONT_BOLD
    for c_i, let in [(6, "F"), (7, "G")]:
        tc = ws4.cell(16, c_i, f"=SUM({let}12:{let}15)")
        tc.font = FONT_BOLD
        tc.number_format = ZAR_FMT
        tc.fill = FILL_SECTION
        tc.border = TOTAL_BORDER
    ws4.cell(17, 5, "SURPLUS / (SHORTFALL) VS RESERVE:").font = FONT_BOLD
    sur = ws4.cell(17, 6, "=B9-F16")
    sur.font = FONT_BOLD
    sur.number_format = ZAR_FMT
    sur.fill = FILL_GREEN

    out1 = "stitchcraft-sa/kit/Guesthouse_Textile_Management_Workbook_ZAR.xlsx"
    wb.save(out1)
    print(f"Saved {out1}")


# ==============================================================================
# WORKBOOK 2: STITCHCRAFT SA MASTER OPERATIONS SYSTEM (INTERNAL OWNER OS)
# ==============================================================================
def build_operations_workbook():
    wb = Workbook()

    # --- TAB 1: 12-STAGE CRM & JOB PIPELINE ---
    ws1 = wb.active
    ws1.title = "1_CRM_Job_Tracker"
    headers1 = [
        "Job ID", "Enquiry Date", "Client Name", "Property / Business", "Segment",
        "Town / Travel Zone", "WhatsApp", "POPIA Opt-In", "Referral Source",
        "Service Category", "Quote #", "Quote Total (ZAR)", "Materials Outlay (ZAR)",
        "Required Deposit (ZAR)", "Deposit Paid (ZAR)", "Stage (1-4)",
        "Due Date", "Balance Due (ZAR)", "Final Paid (ZAR)", "Review Asked?", "6-Month Repeat Note"
    ]
    widths1 = [10, 13, 18, 22, 16, 18, 15, 16, 18, 22, 12, 16, 16, 17, 16, 16, 13, 16, 16, 13, 28]
    add_banner(
        ws1,
        "STITCHCRAFT SA — 12-STAGE CUSTOMER CRM, DEPOSIT GATE & RETENTION TRACKER",
        "Bredasdorp & Overberg | Rule: NEVER order fabric or cut cloth until Column O (Deposit Paid) >= Column N (Required Deposit)!",
        len(headers1)
    )
    style_headers(ws1, 4, headers1, widths1)
    ws1.freeze_panes = "B5"

    crm_rows = [
        ["SC-001", "2026-12-02", "Sample Manager", "7 on South (Example)", "Hospitality", "Zone 0: Bredasdorp", "+27820000000", "Yes - Signed Audit", "In-Person Drop-In", "Blockout Retrofit", "Q-001", 3850, 1650, "=M5+(0.5*(L5-M5))", 2750, "3-In Production", "2026-12-10", "=L5-O5-S5", 0, "No", "Audit Units 2 & 3 mid-Jan"],
        ["SC-002", "2026-12-03", "Sample Homeowner", "Private Holiday Cottage", "Residential", "Zone 1: Struisbaai", "+27830000000", "Enquiry Only", "Facebook Group", "Ready-Made Curtain Hem", "Q-002", 960, 60, "=M6+(0.5*(L6-M6))", 510, "4-Completed", "2026-12-06", "=L6-O6-S6", 450, "Yes", "Stoep cushions in Feb"],
    ]
    for r_i, row_v in enumerate(crm_rows, start=5):
        ws1.row_dimensions[r_i].height = 22
        for c_i, val in enumerate(row_v, start=1):
            cell = ws1.cell(r_i, c_i, val)
            cell.font = FONT_BODY
            cell.border = CELL_BORDER
            if c_i in (12, 13, 14, 15, 18, 19):
                cell.number_format = ZAR_FMT
    for r_i in range(7, 35):
        ws1.row_dimensions[r_i].height = 20
        for c_i in range(1, len(headers1) + 1):
            cell = ws1.cell(r_i, c_i)
            cell.border = CELL_BORDER
            cell.font = FONT_BODY
            if c_i == 14:
                cell.value = f'=IF(L{r_i}="","",M{r_i}+(0.5*(L{r_i}-M{r_i})))'
            elif c_i == 18:
                cell.value = f'=IF(L{r_i}="","",L{r_i}-O{r_i}-S{r_i})'
            if c_i in (12, 13, 14, 15, 18, 19):
                cell.number_format = ZAR_FMT

    # --- TAB 2: CURTAIN METREAGE, QUOTE & DEPOSIT CALCULATOR ---
    ws2 = wb.create_sheet("2_Curtain_&_Quote_Calc")
    add_banner(
        ws2,
        "STITCHCRAFT SA — PRECISION CURTAIN DROP, QUOTE & DEPOSIT CALCULATOR",
        "Yellow cells = Inputs | Green cells = Automatic Outputs | Linked directly to Tab 3 (Printable Client Quote).",
        5
    )
    widths2 = [42, 18, 16, 38, 14]
    for idx, w in enumerate(widths2, 1):
        ws2.column_dimensions[get_column_letter(idx)].width = w

    calc_rows = [
        ("SECTION A: CLIENT & WINDOW DIMENSIONS", None, "", "", "HEADER"),
        ("Client / Establishment Name", "BlueSky Example Room 1", "Text", "Pulls automatically onto Printable Quote", "INPUT"),
        ("Quote Reference Number", "Q-2026-003", "Ref", "Format: Q-YYYY-NNN", "INPUT"),
        ("Job / Window Description", "Main Sea-Facing Bedroom Lined Curtains", "Text", "Appears on Quote line 1", "INPUT"),
        ("Track / Pole Width (mm)", 2600, "mm", "Measure full track width end-to-end (NOT glass)", "INPUT"),
        ("Finished Curtain Drop (mm)", 2220, "mm", "Top of track/eyelet to 10mm above floor", "INPUT"),
        ("Required Fullness Multiplier (2.0 Tape / 2.2 Pleat)", 2.1, "x", "Hospitality TGCSA standard >= 2.0x", "INPUT"),
        ("Usable Fabric Roll Width (excl. selvedges, mm)", 1370, "mm", "Standard 140cm roll = ~1370mm usable", "INPUT"),
        ("Hem + Heading Allowance per Drop (mm)", 300, "mm", "200mm double bottom hem + 100mm heading turn", "INPUT"),
        ("Vertical Pattern Repeat (mm — enter 0 for plain)", 0, "mm", "Adds 1 full repeat allowance per drop if > 0", "INPUT"),
        ("CALCULATED: Number of Fabric Drops Required", "=ROUNDUP((B8*B10)/B11,0)", "Drops", "Always rounded UP to whole drops (never skimp)", "CALC"),
        ("CALCULATED: Cut Length per Drop (mm)", "=IF(B13>0,CEILING(B9+B12,B13),B9+B12)", "mm", "Includes pattern-repeat matching safety", "CALC"),
        ("CALCULATED: Total Face Fabric to Order (Metres)", "=ROUNDUP((B14*B15)/1000*1.03,1)", "Metres", "Includes 3% cutting/squaring safety margin", "CALC"),
        ("CALCULATED: Total 3-Pass Lining to Order (Metres)", "=ROUNDUP((B14*(B9+220))/1000,1)", "Metres", "Lining cut slightly shorter than face drop", "CALC"),
        ("SECTION B: COSTING, TRAVEL & DEPOSIT SPLIT (ZAR)", None, "", "", "HEADER"),
        ("Trade Face Fabric Cost per Metre (ZAR)", 185.00, ZAR_FMT, "Enter 0 if Customer-Supplied Fabric (CMT)", "INPUT"),
        ("3-Pass Coastal Blockout Lining Cost per Metre (ZAR)", 115.00, ZAR_FMT, "Softened 3-pass coastal grade", "INPUT"),
        ("Tracks, Tape, Hooks, Pull-Wands & Zips Cost (ZAR)", 420.00, ZAR_FMT, "Coastal nylon hooks + corded track + wand", "INPUT"),
        ("Materials Handling & Cutting Risk Margin (%)", 0.15, PCT_FMT, "Standard 15% mark-up on sourced materials", "INPUT"),
        ("Inbound Supplier Courier to Bredasdorp (ZAR)", 140.00, ZAR_FMT, "The Courier Guy / Pudo pass-through", "INPUT"),
        ("Workshop Consumables Tier (R35 / R65 / R95)", 65.00, ZAR_FMT, "UV bonded polyester thread, needles, packaging", "INPUT"),
        ("Estimated Workshop + Installation Hours", 7.5, "Hours", "Cut, sew, line, mitre corners, steam & hang", "INPUT"),
        ("Hourly Bench / Site Rate (R200 - R240/hr)", 220.00, ZAR_FMT, "R200 alterations / R220 curtains / R240 Roman", "INPUT"),
        ("Dedicated Return Travel Outside Bredasdorp (km)", 0, "km", "Enter 0 if booked on Shared Thursday Coastal Route!", "INPUT"),
        ("SARS Prescribed Travel Rate per km (ZAR)", 4.95, ZAR_FMT, "Official SARS rate from 1 March 2026 (R4.95/km)", "INPUT"),
        ("Shared Thursday Coastal Route Split Fee (ZAR)", 75.00, ZAR_FMT, "R75 shared route fee (or R0 in Bredasdorp)", "INPUT"),
        ("OUTPUT: Client Materials Line (incl. 15% margin)", "=((B16*B19)+(B17*B20)+B21)*(1+B22)", ZAR_FMT, "Covers all fabric, lining & hardware", "OUT"),
        ("OUTPUT: Courier, Consumables & Travel Line", "=B23+B24+(B27*B28)+B29", ZAR_FMT, "Zero unrecovered delivery bleed", "OUT"),
        ("OUTPUT: Craftsmanship & Fitting Labour Line", "=B25*B26", ZAR_FMT, "Pure workshop & fitting labour", "OUT"),
        ("TOTAL CLIENT QUOTATION (ZAR — Non-VAT Vendor)", "=B30+B31+B32", ZAR_FMT, "Total payable by customer", "TOTAL"),
        ("REQUIRED DEPOSIT BEFORE ORDERING/CUTTING (ZAR)", "=B30+B31+(0.5*B32)", ZAR_FMT, "100% Materials/Courier/Travel + 50% Labour!", "TOTAL"),
        ("FINAL BALANCE ON COMPLETION / HANGING (ZAR)", "=B33-B34", ZAR_FMT, "Remaining 50% Labour via Instant EFT on handover", "OUT"),
        ("INTERNAL: Direct Cash Outlay (Supplier + Fuel)", "=(B16*B19)+(B17*B20)+B21+B23+B24+(B27*B28)+B29", ZAR_FMT, "Note: Deposit (Row 34) exceeds Outlay by R1,000+!", "CALC"),
        ("INTERNAL: Gross Profit (ZAR) & Gross Margin (%)", "=B33-B36", ZAR_FMT, "Target >50% custom / >80% CMT", "CALC"),
        ("INTERNAL: Realised Gross Profit per Bench Hour", "=B37/B25", ZAR_FMT, "Must exceed R220/hr!", "CALC"),
    ]
    for idx, (label, val, fmt, note, kind) in enumerate(calc_rows, start=4):
        ws2.row_dimensions[idx].height = 22
        if kind == "HEADER":
            ws2.merge_cells(start_row=idx, start_column=1, end_row=idx, end_column=4)
            c = ws2.cell(idx, 1, label)
            c.font = FONT_SECTION
            c.fill = FILL_SECTION
            continue
        c1 = ws2.cell(idx, 1, label)
        c2 = ws2.cell(idx, 2, val)
        c3 = ws2.cell(idx, 3, fmt if fmt not in (ZAR_FMT, PCT_FMT) else "")
        c4 = ws2.cell(idx, 4, note)
        for c in (c1, c2, c3, c4):
            c.border = CELL_BORDER
            c.font = FONT_BODY
        c3.alignment = Alignment(horizontal="center")
        if fmt in (ZAR_FMT, PCT_FMT):
            c2.number_format = fmt
        if kind == "INPUT":
            c2.fill = FILL_INPUT
            c2.font = FONT_INPUT
        elif kind == "CALC":
            c2.fill = FILL_ALT
            c2.font = FONT_BOLD
        elif kind in ("OUT", "TOTAL"):
            c1.font = FONT_BOLD
            c2.font = FONT_BOLD
            c2.fill = FILL_GREEN if kind == "TOTAL" else FILL_SECTION

    # --- TAB 3: PRINTABLE CLIENT QUOTATION / INVOICE ---
    ws3 = wb.create_sheet("3_Printable_Client_Quote")
    ws3.page_setup.paperSize = ws3.PAPERSIZE_A4
    ws3.page_setup.fitToWidth = 1
    ws3.column_dimensions["A"].width = 46
    ws3.column_dimensions["B"].width = 14
    ws3.column_dimensions["C"].width = 18
    ws3.column_dimensions["D"].width = 20
    add_banner(
        ws3,
        "STITCHCRAFT SA — QUOTATION & SPECIFICATION SUMMARY",
        "Bredasdorp & Overberg | WhatsApp: +27 67 296 5711 | Curtains, Roman Blinds & Soft Furnishings (By Appointment)",
        4
    )
    ws3.cell(4, 1, "Prepared For:").font = FONT_BOLD
    ws3.cell(4, 2, "='2_Curtain_&_Quote_Calc'!B5").font = FONT_BODY
    ws3.cell(4, 3, "Quote Ref:").font = FONT_BOLD
    ws3.cell(4, 4, "='2_Curtain_&_Quote_Calc'!B6").font = FONT_BOLD
    ws3.cell(5, 1, "Project / Room:").font = FONT_BOLD
    ws3.cell(5, 2, "='2_Curtain_&_Quote_Calc'!B7").font = FONT_BODY
    ws3.cell(5, 3, "Quote Valid:").font = FONT_BOLD
    ws3.cell(5, 4, "14 Days (subject to roll stock)").font = FONT_BODY

    style_headers(ws3, 7, ["Description & Technical Specification", "Qty / Spec", "Unit Basis", "Line Total (ZAR)"], [46, 14, 18, 20])
    q_lines = [
        ("Custom Face Fabric, 3-Pass Coastal Blockout Lining & Non-Rusting Hardware", "='2_Curtain_&_Quote_Calc'!B14", "Drops (2.1x Fullness)", "='2_Curtain_&_Quote_Calc'!B30"),
        ("Workshop Manufacturing, Mitred Corners, Steaming & On-Site Fitting", "='2_Curtain_&_Quote_Calc'!B25", "Workshop Hours", "='2_Curtain_&_Quote_Calc'!B32"),
        ("Inbound Fabric Courier, UV-Bonded Consumables & Route Call-Out", 1, "Project Allowance", "='2_Curtain_&_Quote_Calc'!B31"),
    ]
    for idx, (desc, q, u, tot) in enumerate(q_lines, start=8):
        ws3.row_dimensions[idx].height = 26
        ws3.cell(idx, 1, desc).alignment = Alignment(wrap_text=True, vertical="center")
        ws3.cell(idx, 2, q).alignment = Alignment(horizontal="center", vertical="center")
        ws3.cell(idx, 3, u).alignment = Alignment(horizontal="center", vertical="center")
        c4 = ws3.cell(idx, 4, tot)
        c4.number_format = ZAR_FMT
        for c in range(1, 5):
            ws3.cell(idx, c).border = CELL_BORDER
            ws3.cell(idx, c).font = FONT_BODY

    ws3.cell(12, 3, "TOTAL QUOTATION (ZAR):").font = FONT_BOLD
    t_tot = ws3.cell(12, 4, "='2_Curtain_&_Quote_Calc'!B33")
    t_tot.font = FONT_BOLD
    t_tot.number_format = ZAR_FMT
    t_tot.fill = FILL_SECTION
    t_tot.border = TOTAL_BORDER

    ws3.cell(13, 3, "DEPOSIT TO BOOK & ORDER:").font = FONT_BOLD
    t_dep = ws3.cell(13, 4, "='2_Curtain_&_Quote_Calc'!B34")
    t_dep.font = FONT_BOLD
    t_dep.number_format = ZAR_FMT
    t_dep.fill = FILL_GREEN
    t_dep.border = CELL_BORDER

    ws3.cell(14, 3, "BALANCE ON COMPLETION:").font = FONT_BOLD
    t_bal = ws3.cell(14, 4, "='2_Curtain_&_Quote_Calc'!B35")
    t_bal.font = FONT_BOLD
    t_bal.number_format = ZAR_FMT
    t_bal.border = CELL_BORDER

    terms = [
        "TERMS & CRAFTSMANSHIP NOTES (Non-VAT Registered Small Business):",
        "1. Deposit & Materials: Production & fabric ordering commence upon cleared EFT receipt of the Deposit (100% materials/courier + 50% labour).",
        "2. Final Balance: Payable via Instant EFT or Cash upon completion/installation.",
        "3. Customer's Own Material (CMT): Client-supplied or retail ready-made fabrics are inspected at drop-off; StitchCraft SA cannot warrant pre-existing sun-rot, skew weaves, or shrinkage.",
        "4. EFT Banking Details: StitchCraft SA | Bank Zero Mutual Bank | Cheque Account | Acc No: 80204404903 | Branch Code: 888000 | Ref: Quote Number.",
        "5. Proof of Payment: Please WhatsApp POP to Ian on +27 67 296 5711 so we can lock in your fabric order and completion date immediately."
    ]
    for offset, line in enumerate(terms, start=16):
        c = ws3.cell(offset, 1, line)
        c.font = FONT_BOLD if offset == 16 else Font(name="Calibri", size=9, color="334155")

    # --- TAB 4: WORKSHOP CUTTING & QC JOB CARD ---
    ws4 = wb.create_sheet("4_Workshop_Job_Card")
    add_banner(ws4, "STITCHCRAFT SA — WORKSHOP CUTTING & COASTAL QC JOB CARD", "Print or view on phone at the cutting table. Check twice, cut once!", 4)
    style_headers(ws4, 4, ["Production Checkpoint", "Spec from Calculator", "Tolerance / Rule", "Bench Sign-Off"], [36, 22, 32, 16])
    jc_rows = [
        ("Quote / Job Reference", "='2_Curtain_&_Quote_Calc'!B6", "Label fabric roll immediately", "[  ]"),
        ("Verified Steel-Tape Track Width (mm)", "='2_Curtain_&_Quote_Calc'!B8", "Site-verified (never client guess)", "[  ]"),
        ("Verified Finished Drop (mm)", "='2_Curtain_&_Quote_Calc'!B9", "10mm floor clearance / +150mm sill", "[  ]"),
        ("Number of Drops to Cut", "='2_Curtain_&_Quote_Calc'!B14", "Check grain direction & pile!", "[  ]"),
        ("Exact Cut Length per Face Drop (mm)", "='2_Curtain_&_Quote_Calc'!B15", "Square weave before first cut", "[  ]"),
        ("Lining Total Metres & Spec", "='2_Curtain_&_Quote_Calc'!B17", "3-Pass coastal lining, free-hanging hem", "[  ]"),
        ("Coastal Hardware & Heading Check", "Nylon Hooks / UV Thread", "Zero mild-steel hooks on coastal jobs", "[  ]"),
        ("Mitred Weighted Corners & Steam Press", "Double 100mm Hem", "Hang-test & photo before packing", "[  ]"),
    ]
    for idx, (cp, sp, rl, sg) in enumerate(jc_rows, start=5):
        ws4.row_dimensions[idx].height = 24
        ws4.cell(idx, 1, cp).font = FONT_BOLD
        ws4.cell(idx, 2, sp).alignment = Alignment(horizontal="center")
        ws4.cell(idx, 3, rl).font = FONT_BODY
        ws4.cell(idx, 4, sg).alignment = Alignment(horizontal="center")
        for c in range(1, 5):
            ws4.cell(idx, c).border = CELL_BORDER

    # --- TAB 5: 13-WEEK BUSINESS INTELLIGENCE DASHBOARD ---
    ws5 = wb.create_sheet("5_Weekly_KPI_Dashboard")
    headers5 = [
        "Week", "Week Ending", "Phase", "Enquiries", "Quotes Sent", "Quotes Won",
        "Win Rate %", "Service Cash (ZAR)", "Kit Units", "Kit Net Cash (ZAR)",
        "Total Cash In (ZAR)", "Direct Job Costs (ZAR)", "Billable Hrs",
        "Gross Profit (ZAR)", "GP %", "Realised R/Hr", "Fixed Overhead (ZAR)",
        "Net Operating Cash (ZAR)", "Unpaid Completed (ZAR)", "Admin Hrs"
    ]
    widths5 = [8, 13, 10, 11, 12, 12, 12, 16, 10, 15, 16, 17, 12, 16, 10, 14, 16, 18, 18, 11]
    add_banner(
        ws5,
        "STITCHCRAFT SA — 13-WEEK PERFORMANCE & CASH-FLOW DASHBOARD (REALISTIC TARGET BASELINE)",
        "Update 1 row every Friday at 16:30 (20 mins). Green = Realistic 90-Day Plan Trajectory (R68,030 Cash | R46,347 GP | R40,300 Net Surplus).",
        len(headers5)
    )
    style_headers(ws5, 4, headers5, widths5)
    ws5.freeze_panes = "D5"

    weeks_data = [
        ("W01", "2026-12-06", "Phase 1", 4, 3, 2, 1400, 0, 0, 250, 6.0, 1650, 0, 3.5),
        ("W02", "2026-12-13", "Phase 1", 6, 5, 3, 2800, 0, 0, 650, 10.5, 400, 400, 3.5),
        ("W03", "2026-12-20", "Phase 1", 7, 5, 3, 3900, 0, 0, 950, 14.0, 400, 700, 3.0),
        ("W04", "2026-12-27", "Phase 1", 4, 3, 2, 2400, 0, 0, 600, 9.0, 399, 700, 2.5),
        ("W05", "2027-01-03", "Phase 2", 5, 4, 2, 3200, 1, 188, 900, 11.0, 400, 600, 3.0),
        ("W06", "2027-01-10", "Phase 2", 8, 6, 3, 5100, 2, 375, 1650, 16.0, 400, 900, 3.0),
        ("W07", "2027-01-17", "Phase 2", 10, 7, 4, 6800, 2, 375, 2350, 20.5, 400, 1200, 3.0),
        ("W08", "2027-01-24", "Phase 2", 9, 7, 4, 7600, 1, 187, 2995, 22.0, 399, 1500, 3.0),
        ("W09", "2027-01-31", "Phase 2", 9, 6, 4, 7100, 2, 569, 2450, 21.0, 400, 1400, 2.5),
        ("W10", "2027-02-07", "Phase 3", 10, 7, 4, 8200, 2, 568, 2750, 24.0, 400, 1600, 2.5),
        ("W11", "2027-02-14", "Phase 3", 11, 8, 5, 8800, 2, 568, 3050, 25.5, 400, 1800, 2.5),
        ("W12", "2027-02-21", "Phase 3", 11, 8, 5, 9100, 2, 567, 3088, 26.5, 399, 2000, 2.5),
        ("W13", "2027-02-28", "Phase 3", 9, 6, 3, 1630, 0, 0, 0, 7.0, 0, 2000, 2.5),
    ]
    # Note: let's check Service Cash + Kit Gross/Net so Total Cash Collected matches R68,030 exactly!
    # Wait: in our Master Strategy Realistic Cash Collected = R68,030 (R64,500 service cash + R3,530 gross Kit sales, with Paystack R103 fee inside Direct Job Costs R21,683!).
    # Let's make Column J = Kit Gross Cash (ZAR) so Total Cash In = R68,030 and Direct Job Costs = R21,683 -> GP = R46,347 -> Fixed = R6,047 -> Net = R40,300!
    ws5.cell(4, 10, "Kit Cash (ZAR)")
    weeks_exact = [
        ("W01", "2026-12-06", "Phase 1", 4, 3, 2, 1400, 0, 0, 250, 6.0, 1650, 0, 3.5),
        ("W02", "2026-12-13", "Phase 1", 6, 5, 3, 2800, 0, 0, 650, 10.5, 400, 400, 3.5),
        ("W03", "2026-12-20", "Phase 1", 7, 5, 3, 3900, 0, 0, 950, 14.0, 400, 700, 3.0),
        ("W04", "2026-12-27", "Phase 1", 4, 3, 2, 2400, 0, 0, 600, 9.0, 399, 700, 2.5),
        ("W05", "2027-01-03", "Phase 2", 5, 4, 2, 3200, 1, 195, 908, 11.0, 400, 600, 3.0),
        ("W06", "2027-01-10", "Phase 2", 8, 6, 3, 5100, 2, 390, 1665, 16.0, 400, 900, 3.0),
        ("W07", "2027-01-17", "Phase 2", 10, 7, 4, 6800, 2, 390, 2365, 20.5, 400, 1200, 3.0),
        ("W08", "2027-01-24", "Phase 2", 9, 7, 4, 7600, 1, 195, 2957, 22.0, 399, 1500, 3.0),
        ("W09", "2027-01-31", "Phase 2", 9, 6, 4, 5100, 2, 590, 2222, 17.5, 400, 1500, 2.5),
        ("W10", "2027-02-07", "Phase 3", 10, 7, 4, 6800, 2, 590, 2522, 21.5, 400, 1600, 2.5),
        ("W11", "2027-02-14", "Phase 3", 11, 8, 5, 7600, 2, 590, 2922, 23.5, 400, 1800, 2.5),
        ("W12", "2027-02-21", "Phase 3", 11, 8, 5, 7800, 2, 590, 2972, 24.5, 399, 2000, 2.5),
        ("W13", "2027-02-27", "Phase 3", 9, 6, 3, 4000, 0, 0, 700, 14.0, 0, 2000, 2.5),
    ]
    for idx, wd in enumerate(weeks_exact, start=5):
        r = idx
        ws5.row_dimensions[r].height = 21
        ws5.cell(r, 1, wd[0]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 2, wd[1]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 3, wd[2]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 4, wd[3]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 5, wd[4]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 6, wd[5]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 7, f"=IF(E{r}>0,F{r}/E{r},0)").number_format = PCT_FMT
        ws5.cell(r, 8, wd[6]).number_format = ZAR_INT
        ws5.cell(r, 9, wd[7]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 10, wd[8]).number_format = ZAR_INT
        ws5.cell(r, 11, f"=H{r}+J{r}").number_format = ZAR_INT
        ws5.cell(r, 12, wd[9]).number_format = ZAR_INT
        ws5.cell(r, 13, wd[10]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 14, f"=K{r}-L{r}").number_format = ZAR_INT
        ws5.cell(r, 15, f"=IF(K{r}>0,N{r}/K{r},0)").number_format = PCT_FMT
        ws5.cell(r, 16, f"=IF(M{r}>0,N{r}/M{r},0)").number_format = ZAR_INT
        ws5.cell(r, 17, wd[11]).number_format = ZAR_INT
        ws5.cell(r, 18, f"=N{r}-Q{r}").number_format = ZAR_INT
        ws5.cell(r, 19, wd[12]).number_format = ZAR_INT
        ws5.cell(r, 20, wd[13]).alignment = Alignment(horizontal="center")
        for c in range(1, 21):
            ws5.cell(r, c).border = CELL_BORDER
            ws5.cell(r, c).font = FONT_BODY

    tr = 18
    ws5.row_dimensions[tr].height = 25
    ws5.cell(tr, 1, "90-DAY").font = FONT_BOLD
    ws5.cell(tr, 2, "REALISTIC").font = FONT_BOLD
    ws5.cell(tr, 3, "TOTALS").font = FONT_BOLD
    sum_cols = [4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 17, 18, 20]
    for sc in sum_cols:
        let = get_column_letter(sc)
        c = ws5.cell(tr, sc, f"=SUM({let}5:{let}17)")
        c.font = FONT_BOLD
        c.fill = FILL_GREEN
        c.border = TOTAL_BORDER
        if sc in (8, 10, 11, 12, 14, 17, 18):
            c.number_format = ZAR_INT
    ws5.cell(tr, 7, "=F18/E18").number_format = PCT_FMT
    ws5.cell(tr, 7).font = FONT_BOLD
    ws5.cell(tr, 15, "=N18/K18").number_format = PCT_FMT
    ws5.cell(tr, 15).font = FONT_BOLD
    ws5.cell(tr, 16, "=N18/M18").number_format = ZAR_INT
    ws5.cell(tr, 16).font = FONT_BOLD
    ws5.cell(tr, 19, "=S17").number_format = ZAR_INT
    ws5.cell(tr, 19).font = FONT_BOLD

    out2 = "stitchcraft-sa/operations/StitchCraft_SA_Master_Operations_System.xlsx"
    wb.save(out2)
    print(f"Saved {out2}")


if __name__ == "__main__":
    build_guesthouse_kit_workbook()
    build_operations_workbook()

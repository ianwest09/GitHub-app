#!/usr/bin/env python3
"""
StitchCraft SA — Interactive Deliverable Viewer & Mobile Quote Hub
Serves all generated PDFs, Excel workbooks, Markdown strategies, copy-paste templates,
and a live Curtain Quote & Deposit Calculator on 0.0.0.0:8080 for Arena Live Preview.
"""
import html
import json
import mimetypes
import os
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

import markdown
import openpyxl
import pymupdf

ROOT = Path(__file__).resolve().parent
WEBSITE_DIR = ROOT / "website"
PREVIEW_CACHE = ROOT.parent / ".preview-stitchcraft-pages"

# Bank details are NOT stored in this public repo. They are read from the git-ignored
# file private_bank_details.json (or env vars) so the local Owner Hub can still show them.
_BANK = {"account": "[account no. - see private Drive]", "branch": "[branch]"}
_bank_file = ROOT / "private_bank_details.json"
if _bank_file.is_file():
    _BANK.update(json.loads(_bank_file.read_text(encoding="utf-8")))
_BANK["account"] = os.environ.get("STITCHCRAFT_BANK_ACCOUNT", _BANK["account"])
_BANK["branch"] = os.environ.get("STITCHCRAFT_BANK_BRANCH", _BANK["branch"])
PREVIEW_CACHE.mkdir(parents=True, exist_ok=True)

PDF_DOCS = {
    "kit": {
        "title": "The Guesthouse Textile Management Kit (SA Edition — Paid R295 Product)",
        "rel_path": "kit/The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf",
        "desc": "12-Page Print-Ready A4 Field Guide & Printable Hospitality Operations Forms Pack",
    },
    "free": {
        "title": "Free Sample: Overberg 15-Minute Room Textile Audit (Lead Magnet)",
        "rel_path": "kit/Free_Sample_Overberg_Room_Textile_Audit.pdf",
        "desc": "2-Page Double-Sided A4 Inspection Checklist & Measuring Guide (+27 67 296 5711)",
    },
    "ops": {
        "title": "StitchCraft SA — Day-1 Commercial, Legal & B2B Toolkit",
        "rel_path": "operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf",
        "desc": "4-Page ZAR Rate Card, Bank Zero EFT & CMT Terms, Letting-Agency Proposal & Dual-Up A5 Flyers",
    },
    "phone_pdf": {
        "title": "Android Phone Setup: WhatsApp Scripts, Bank Zero Quick Replies & AI Prompts",
        "rel_path": "operations/StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf",
        "desc": "3-Page Android Copy-Paste PDF (No Markdown viewer needed on your phone!)",
    },
}

XLSX_DOCS = {
    "ops_xlsx": {
        "title": "StitchCraft SA Master Operations System (.xlsx)",
        "rel_path": "operations/StitchCraft_SA_Master_Operations_System.xlsx",
    },
    "kit_xlsx": {
        "title": "Guesthouse Textile Management Workbook ZAR (.xlsx)",
        "rel_path": "kit/Guesthouse_Textile_Management_Workbook_ZAR.xlsx",
    },
}

MD_DOCS = {
    "strategy": {
        "title": "90-Day Master Strategic Execution Plan (All 16 Deliverables)",
        "rel_path": "StitchCraft_SA_90_Day_Master_Strategy.md",
    },
    "whatsapp": {
        "title": "WhatsApp Business & Paystack Storefront Copy-Paste Pack",
        "rel_path": "operations/WhatsApp_Business_and_Paystack_Setup_Copy.md",
    },
    "ai_sop": {
        "title": "Phone-First AI Operating Procedure & Mobile Prompts",
        "rel_path": "templates/05_AI_Operating_Procedure_and_Prompts.md",
    },
    "checklist_md": {
        "title": "Free Sample Room Textile Audit (Markdown Source)",
        "rel_path": "templates/04_Free_Sample_Guesthouse_Room_Textile_Checklist.md",
    },
}

DOWNLOAD_FILES = [
    ("StitchCraft_SA_Complete_Phone_Pack.zip", "COMPLETE PHONE PACK (All PDFs, Sheets, Offline App & Strategy in 1 Zip)", "All-in-One Zip"),
    ("operations/StitchCraft_SA_Offline_Phone_Quoter.html", "Offline Android Phone Quote Calculator & Script Board (.html — Zero Data Needed)", "Phone App"),
    ("operations/StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf", "Android Copy-Paste Guide: WhatsApp Setup, Bank Zero Replies & AI Prompts (PDF)", "Phone PDF"),
    ("operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf", "Day-1 Rate Card, Bank Zero Terms, Agency Proposal & A5 Flyers (PDF)", "Phone PDF"),
    ("kit/Free_Sample_Overberg_Room_Textile_Audit.pdf", "Free Lead Magnet: 2-Page Room Textile Audit Checklist (PDF — Send on WhatsApp)", "Lead Magnet"),
    ("kit/The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf", "The Guesthouse Textile Management Kit (12-Page Commercial PDF)", "Digital Product"),
    ("operations/StitchCraft_SA_Master_Operations_System.xlsx", "Owner Master Operations System (5-Tab CRM/Quote/KPI .xlsx for Google Sheets)", "Google Sheets"),
    ("kit/Guesthouse_Textile_Management_Workbook_ZAR.xlsx", "Guesthouse Textile Management Workbook (4-Tab .xlsx)", "Digital Product"),
    ("kit/Guesthouse_Textile_Management_Kit_Paystack_Bundle.zip", "Ready-to-Upload Paystack Product Bundle (.zip)", "Paystack Upload"),
    ("StitchCraft_SA_90_Day_Master_Strategy.md", "Master 90-Day Strategy (All 16 Deliverables .md)", "Strategy"),
    ("templates/01_Customer_CRM_and_Job_Tracker.csv", "Google Sheets Import: Customer CRM (.csv)", "CSV Template"),
    ("templates/02_Quote_and_Margin_Calculator.csv", "Google Sheets Import: Quote Calculator (.csv)", "CSV Template"),
    ("templates/03_Weekly_KPI_Dashboard.csv", "Google Sheets Import: 13-Week KPI Dashboard (.csv)", "CSV Template"),
]


def ensure_pdf_previews():
    manifest = {}
    for key, meta in PDF_DOCS.items():
        pdf_file = ROOT / meta["rel_path"]
        if not pdf_file.is_file():
            # Private/paid files are git-ignored; download them from the owner's Google Drive to preview them
            continue
        doc = pymupdf.open(str(pdf_file))
        pages = []
        for idx, page in enumerate(doc):
            img_name = f"{key}_page_{idx + 1:02d}.png"
            img_path = PREVIEW_CACHE / img_name
            if not img_path.exists() or img_path.stat().st_mtime < pdf_file.stat().st_mtime:
                pix = page.get_pixmap(dpi=150)
                pix.save(str(img_path))
            pages.append(f"pages/{img_name}")
        manifest[key] = {**meta, "page_count": len(pages), "pages": pages}
    return manifest


def load_xlsx_preview(rel_path):
    wb_val = openpyxl.load_workbook(str(ROOT / rel_path), data_only=False)
    sheets = []
    for name in wb_val.sheetnames:
        ws = wb_val[name]
        rows = []
        for r in range(1, min(ws.max_row + 1, 42)):
            row_vals = []
            non_empty = False
            for c in range(1, min(ws.max_column + 1, 22)):
                v = ws.cell(r, c).value
                if v is not None and str(v).strip() != "":
                    non_empty = True
                row_vals.append("" if v is None else str(v))
            if non_empty:
                rows.append(row_vals)
        sheets.append({"name": name, "rows": rows})
    return sheets


PDF_MANIFEST = ensure_pdf_previews()
XLSX_CACHE = {
    k: {**v, "sheets": load_xlsx_preview(v["rel_path"])}
    for k, v in XLSX_DOCS.items()
    if (ROOT / v["rel_path"]).is_file()
}
MD_CACHE = {}
for k, v in MD_DOCS.items():
    if not (ROOT / v["rel_path"]).is_file():
        continue
    raw = (ROOT / v["rel_path"]).read_text(encoding="utf-8")
    rendered = markdown.markdown(raw, extensions=["tables", "fenced_code"])
    MD_CACHE[k] = {**v, "html": rendered, "raw": raw}

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>StitchCraft SA — 90-Day Execution & Deliverable Hub</title>
<link rel="icon" href="/assets/brand/favicon.svg" type="image/svg+xml"/>
<style>
  :root {
    --slate: #1E3A4C;
    --slate-mid: #2E556E;
    --ochre: #B86B35;
    --cream: #F8F6F1;
    --bg: #F3F5F7;
    --card: #FFFFFF;
    --text: #1E293B;
    --muted: #475569;
    --border: #CBD5E1;
    --green: #1E8449;
    --green-bg: #E8F5E9;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.55;
  }
  header {
    background: var(--slate);
    color: #fff;
    border-bottom: 4px solid var(--ochre);
    padding: 18px 24px;
  }
  .header-inner {
    max-width: 1240px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }
  .brand-title { font-size: 1.35rem; font-weight: 800; letter-spacing: 0.01em; margin: 0; }
  .brand-sub { font-size: 0.88rem; color: #E2E8F0; margin: 3px 0 0; }
  .badge-bar { display: flex; flex-wrap: wrap; gap: 8px; }
  .badge {
    background: rgba(255,255,255,0.13);
    border: 1px solid rgba(255,255,255,0.25);
    padding: 5px 10px;
    border-radius: 6px;
    font-size: 0.78rem;
    font-weight: 600;
  }
  nav.tabs {
    background: #fff;
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 20;
  }
  .tabs-inner {
    max-width: 1240px;
    margin: 0 auto;
    display: flex;
    overflow-x: auto;
    gap: 4px;
    padding: 0 16px;
  }
  .tab-btn {
    border: none;
    background: transparent;
    padding: 13px 16px;
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--muted);
    cursor: pointer;
    border-bottom: 3px solid transparent;
    white-space: nowrap;
  }
  .tab-btn:hover { color: var(--slate); }
  .tab-btn.active {
    color: var(--slate);
    border-bottom-color: var(--ochre);
  }
  main {
    max-width: 1240px;
    margin: 0 auto;
    padding: 22px 16px 56px;
  }
  .panel { display: none; }
  .panel.active { display: block; }
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
    margin-bottom: 22px;
  }
  .kpi-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-top: 3px solid var(--slate);
    border-radius: 8px;
    padding: 14px 16px;
  }
  .kpi-card.accent { border-top-color: var(--ochre); }
  .kpi-card.green { border-top-color: var(--green); }
  .kpi-label { font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); font-weight: 700; }
  .kpi-val { font-size: 1.45rem; font-weight: 800; color: var(--slate); margin: 4px 0 2px; }
  .kpi-note { font-size: 0.8rem; color: var(--muted); }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 18px 20px;
    margin-bottom: 18px;
  }
  .card h2 { margin-top: 0; color: var(--slate); font-size: 1.15rem; }
  .file-table, .data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.87rem;
  }
  .file-table th, .data-table th {
    background: var(--slate);
    color: #fff;
    text-align: left;
    padding: 9px 10px;
    font-weight: 600;
  }
  .file-table td, .data-table td {
    padding: 9px 10px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }
  .file-table tr:nth-child(even) td, .data-table tr:nth-child(even) td { background: var(--cream); }
  .btn {
    display: inline-block;
    background: var(--slate);
    color: #fff;
    text-decoration: none;
    border: none;
    padding: 7px 13px;
    border-radius: 6px;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
  }
  .btn:hover { background: var(--slate-mid); }
  .btn.ochre { background: var(--ochre); }
  .btn.outline {
    background: #fff;
    color: var(--slate);
    border: 1px solid var(--slate);
  }
  .sub-pills { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
  .pill {
    padding: 8px 14px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: #fff;
    color: var(--text);
    font-weight: 600;
    font-size: 0.85rem;
    cursor: pointer;
  }
  .pill.active {
    background: var(--slate);
    color: #fff;
    border-color: var(--slate);
  }
  .pdf-pages {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 20px;
    background: #CBD5E1;
    padding: 20px 12px;
    border-radius: 8px;
  }
  .pdf-page-wrap {
    background: #fff;
    max-width: 850px;
    width: 100%;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.18);
    border-radius: 4px;
    overflow: hidden;
  }
  .pdf-page-wrap img { width: 100%; height: auto; display: block; }
  .pdf-page-caption {
    background: var(--slate);
    color: #fff;
    font-size: 0.78rem;
    padding: 5px 12px;
    display: flex;
    justify-content: space-between;
  }
  .md-body {
    max-width: 960px;
    line-height: 1.65;
  }
  .md-body h1, .md-body h2, .md-body h3 { color: var(--slate); margin-top: 1.4em; }
  .md-body h1 { border-bottom: 2px solid var(--ochre); padding-bottom: 6px; }
  .md-body table { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 0.84rem; display: block; overflow-x: auto; }
  .md-body th { background: var(--slate); color: #fff; padding: 7px 9px; text-align: left; }
  .md-body td { border: 1px solid var(--border); padding: 7px 9px; }
  .md-body tr:nth-child(even) td { background: var(--cream); }
  .md-body blockquote {
    margin: 12px 0;
    padding: 10px 14px;
    background: var(--cream);
    border-left: 4px solid var(--ochre);
  }
  .calc-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
    gap: 18px;
  }
  .form-row { margin-bottom: 10px; }
  .form-row label { display: block; font-size: 0.82rem; font-weight: 700; margin-bottom: 3px; color: var(--slate); }
  .form-row input, .form-row select {
    width: 100%;
    padding: 8px 10px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 0.92rem;
    background: #FEF9E7;
    font-weight: 600;
  }
  .result-box {
    background: var(--cream);
    border: 1px solid var(--border);
    border-left: 4px solid var(--slate);
    border-radius: 6px;
    padding: 12px 14px;
    margin-bottom: 12px;
  }
  .result-box.deposit { background: var(--green-bg); border-left-color: var(--green); }
  .table-scroll { overflow-x: auto; }
  textarea.wa-preview {
    width: 100%;
    min-height: 175px;
    padding: 10px;
    font-family: inherit;
    font-size: 0.86rem;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: #fff;
  }
  .tag {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.74rem;
    font-weight: 700;
    background: #EAF1F5;
    color: var(--slate);
  }
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <div>
      <img src="/assets/brand/stitchcraft-logo-white.svg" alt="StitchCraft" style="height:64px;width:auto;float:left;margin-right:16px"/>
      <h1 class="brand-title">STITCHCRAFT SA — 90-DAY EXECUTION &amp; DELIVERABLE VIEWER</h1>
      <p class="brand-sub">Bredasdorp &amp; Overberg | Curtains, Coastal Blockout Linings, Roman Blinds &amp; <i>The Guesthouse Textile Management Kit</i></p>
    </div>
    <div class="badge-bar">
      <a class="badge" href="/" style="background:#1e7e45;color:#fff;text-decoration:none">← View the public website</a>
      <span class="badge">WhatsApp: +27 67 296 5711</span>
      <span class="badge">Bank Zero Cheque: __BANK_ACC__ (Br: __BANK_BRANCH__)</span>
      <span class="badge">Software Subscriptions: R0.00 / mo</span>
    </div>
  </div>
</header>

<nav class="tabs">
  <div class="tabs-inner">
    <button class="tab-btn active" onclick="switchTab('overview', this)">1. All Work &amp; Downloads</button>
    <button class="tab-btn" onclick="switchTab('pdfs', this)">2. Print-Ready PDFs (Visual Viewer)</button>
    <button class="tab-btn" onclick="switchTab('calc', this)">3. Live Quote &amp; Deposit Calculator</button>
    <button class="tab-btn" onclick="switchTab('sheets', this)">4. Excel Workbooks (.xlsx)</button>
    <button class="tab-btn" onclick="switchTab('docs', this)">5. Full 90-Day Strategy &amp; Copy</button>
  </div>
</nav>

<main>
  <!-- PANEL 1: OVERVIEW & DOWNLOADS -->
  <section id="panel-overview" class="panel active">
    <div class="card" style="border:2px solid var(--ochre);background:#FFFDF9;">
      <h2 style="margin-bottom:6px;">📲 Quick Download to Your Android Phone (Tap Any Button Below)</h2>
      <p style="margin-top:0;font-size:0.88rem;color:var(--muted);">
        All files are mobile-ready (PDFs open natively on Android; <code>.xlsx</code> opens in the free <b>Google Sheets</b> app; the Offline Quoter opens in Chrome even with mobile data OFF).
      </p>
      <a class="btn ochre" style="display:block;text-align:center;padding:14px;font-size:1rem;margin-bottom:14px;" href="download/StitchCraft_SA_Complete_Phone_Pack.zip" target="_blank" rel="noopener" download>
        ⬇ Download EVERYTHING to Phone (Single .zip — 178 KB)
      </a>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px;">
        <a class="btn" style="padding:11px;text-align:center;" href="download/operations%2FStitchCraft_SA_Offline_Phone_Quoter.html" target="_blank" rel="noopener" download>1. Offline Phone Quoter &amp; Scripts (.html)</a>
        <a class="btn" style="padding:11px;text-align:center;" href="download/operations%2FStitchCraft_SA_Day1_Commercial_Toolkit.pdf" target="_blank" rel="noopener" download>2. Rate Card, Bank Zero &amp; Flyers (.pdf)</a>
        <a class="btn" style="padding:11px;text-align:center;" href="download/operations%2FStitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf" target="_blank" rel="noopener" download>3. WhatsApp Setup &amp; AI Prompts (.pdf)</a>
        <a class="btn" style="padding:11px;text-align:center;" href="download/kit%2FFree_Sample_Overberg_Room_Textile_Audit.pdf" target="_blank" rel="noopener" download>4. Free 2-Page Room Checklist (.pdf)</a>
        <a class="btn" style="padding:11px;text-align:center;" href="download/kit%2FThe_Guesthouse_Textile_Management_Kit_SA_Edition.pdf" target="_blank" rel="noopener" download>5. Guesthouse Textile Kit — 12p (.pdf)</a>
        <a class="btn" style="padding:11px;text-align:center;" href="download/operations%2FStitchCraft_SA_Master_Operations_System.xlsx" target="_blank" rel="noopener" download>6. Owner CRM &amp; Quoter (.xlsx Sheets)</a>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">90-Day Realistic Cash Target</div>
        <div class="kpi-val">R68,030</div>
        <div class="kpi-note">Conservative: R35,475 | Stretch: R103,500</div>
      </div>
      <div class="kpi-card green">
        <div class="kpi-label">90-Day Gross Profit (Cash)</div>
        <div class="kpi-val">R46,347</div>
        <div class="kpi-note">68.1% blended margin | Net Cash: R40,300</div>
      </div>
      <div class="kpi-card accent">
        <div class="kpi-label">Digital Product MVP</div>
        <div class="kpi-val">R195 &rarr; R295</div>
        <div class="kpi-note">12-Page SA Field Guide + 4-Tab .xlsx</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Total Deliverables Built</div>
        <div class="kpi-val">12 Files Ready</div>
        <div class="kpi-note">Stamped with +27 67 296 5711 &amp; Bank Zero</div>
      </div>
    </div>

    <div class="card">
      <h2>Complete Inventory of Work Completed So Far</h2>
      <p style="margin-top:0;color:var(--muted);font-size:0.9rem;">
        Every deliverable below is saved inside <code>stitchcraft-sa/</code> in your repository. Click <b>View Here</b> to inspect directly inside this browser hub, or <b>Download</b> to save onto your phone/computer.
      </p>
      <div class="table-scroll">
        <table class="file-table" id="downloads-table">
          <thead>
            <tr>
              <th>Category</th>
              <th>Deliverable Title</th>
              <th>Workspace Path</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- PANEL 2: PDF VISUAL GALLERY -->
  <section id="panel-pdfs" class="panel">
    <div class="card">
      <h2>Print-Ready PDF Visual Inspector</h2>
      <div class="sub-pills" id="pdf-pills"></div>
      <div id="pdf-meta-bar" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px;"></div>
      <div class="pdf-pages" id="pdf-pages-container"></div>
    </div>
  </section>

  <!-- PANEL 3: LIVE MOBILE QUOTE & DEPOSIT CALCULATOR -->
  <section id="panel-calc" class="panel">
    <div class="card">
      <h2>Interactive Curtain Drop, Quote &amp; Deposit Calculator (ZAR)</h2>
      <p style="margin-top:0;color:var(--muted);font-size:0.88rem;">
        Matches <code>StitchCraft_SA_Master_Operations_System.xlsx</code> Tab 2. Enforces your <b>100% Materials + Courier + 50% Labour Deposit</b> rule and generates a ready-to-send WhatsApp message with your <b>Bank Zero</b> details.
      </p>
      <div class="calc-grid">
        <div>
          <div class="form-row"><label>Client / Guesthouse Name</label><input id="c_client" value="BlueSky Guesthouse (Example)" oninput="recalc()"/></div>
          <div class="form-row"><label>Quote Ref #</label><input id="c_ref" value="Q-2026-001" oninput="recalc()"/></div>
          <div class="form-row"><label>Window / Item Description</label><input id="c_desc" value="Main Sea-Facing Bedroom Lined Curtains" oninput="recalc()"/></div>
          <div class="form-row"><label>Track Width (mm)</label><input type="number" id="c_tw" value="2600" oninput="recalc()"/></div>
          <div class="form-row"><label>Finished Drop (mm)</label><input type="number" id="c_drop" value="2220" oninput="recalc()"/></div>
          <div class="form-row">
            <label>Heading Fullness Multiplier</label>
            <select id="c_full" onchange="recalc()">
              <option value="2.0">2.0x — Standard Woven Tape / Wave</option>
              <option value="2.1" selected>2.1x — Hospitality Full Tape</option>
              <option value="2.3">2.3x — Double / Triple Pinch Pleat</option>
              <option value="1.05">1.05x — Flat Roman Blind</option>
            </select>
          </div>
          <div class="form-row"><label>Usable Fabric Roll Width (mm)</label><input type="number" id="c_fw" value="1370" oninput="recalc()"/></div>
          <div class="form-row"><label>Pattern Repeat (mm — 0 for plain)</label><input type="number" id="c_rep" value="0" oninput="recalc()"/></div>
        </div>

        <div>
          <div class="form-row"><label>Trade Face Fabric Cost / m (ZAR — 0 if CMT)</label><input type="number" id="c_fcost" value="185" oninput="recalc()"/></div>
          <div class="form-row"><label>3-Pass Coastal Blockout Lining / m (ZAR)</label><input type="number" id="c_lcost" value="115" oninput="recalc()"/></div>
          <div class="form-row"><label>Tracks / Nylon Hooks / Pull-Wands / Zips (ZAR)</label><input type="number" id="c_hw" value="420" oninput="recalc()"/></div>
          <div class="form-row"><label>Inbound Supplier Courier (ZAR)</label><input type="number" id="c_cour" value="140" oninput="recalc()"/></div>
          <div class="form-row"><label>Consumables Allowance (R35 / R65 / R95)</label><input type="number" id="c_cons" value="65" oninput="recalc()"/></div>
          <div class="form-row"><label>Workshop + Fitting Hours</label><input type="number" step="0.5" id="c_hrs" value="7.5" oninput="recalc()"/></div>
          <div class="form-row"><label>Bench Hourly Rate (R200 – R240/hr)</label><input type="number" id="c_rate" value="220" oninput="recalc()"/></div>
          <div class="form-row">
            <label>Overberg Travel / Route Zone (SARS R4.95/km)</label>
            <select id="c_zone" onchange="recalc()">
              <option value="0">Zone 0: Bredasdorp Town (R0)</option>
              <option value="75" selected>Shared Thursday Coastal Route Split (R75)</option>
              <option value="160">Dedicated Trip: Napier 32km RT (R160)</option>
              <option value="240">Dedicated Trip: Arniston 48km RT (R240)</option>
              <option value="295">Dedicated Trip: Struisbaai 60km RT (R295)</option>
              <option value="345">Dedicated Trip: L'Agulhas 70km RT (R345)</option>
            </select>
          </div>
        </div>

        <div>
          <div class="result-box" id="res_specs"></div>
          <div class="result-box deposit" id="res_money"></div>
          <div class="result-box" id="res_profit"></div>
          <label style="font-size:0.82rem;font-weight:700;color:var(--slate);display:block;margin-bottom:4px;">Ready-to-Send WhatsApp Quote &amp; Deposit Message:</label>
          <textarea class="wa-preview" id="wa_text" readonly></textarea>
          <button class="btn ochre" style="margin-top:8px;width:100%;" onclick="copyWa()">Copy WhatsApp Quote Message</button>
          <div id="copy_msg" style="font-size:0.8rem;color:var(--green);font-weight:700;margin-top:5px;"></div>
        </div>
      </div>
    </div>
  </section>

  <!-- PANEL 4: EXCEL WORKBOOKS INSPECTOR -->
  <section id="panel-sheets" class="panel">
    <div class="card">
      <h2>Excel / Google Sheets Workbooks Inspector</h2>
      <div class="sub-pills" id="xlsx-pills"></div>
      <div class="sub-pills" id="sheet-tab-pills"></div>
      <div class="table-scroll" id="sheet-table-wrap"></div>
    </div>
  </section>

  <!-- PANEL 5: FULL STRATEGY & COPY READER -->
  <section id="panel-docs" class="panel">
    <div class="card">
      <div class="sub-pills" id="md-pills"></div>
      <div id="md-actions" style="margin-bottom:14px;"></div>
      <div class="md-body" id="md-container"></div>
    </div>
  </section>
</main>

<script>
let APP_DATA = null;
let curXlsx = 'ops_xlsx';
let curSheetIdx = 0;

function switchTab(id, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('panel-' + id).classList.add('active');
  if (btn) btn.classList.add('active');
}

function openViewerTarget(type, key) {
  const btns = document.querySelectorAll('.tab-btn');
  if (type === 'pdf') {
    switchTab('pdfs', btns[1]);
    renderPdf(key);
  } else if (type === 'xlsx') {
    switchTab('sheets', btns[3]);
    curXlsx = key;
    curSheetIdx = 0;
    renderXlsx();
  } else if (type === 'md') {
    switchTab('docs', btns[4]);
    renderMd(key);
  }
}

function renderDownloads() {
  const tbody = document.querySelector('#downloads-table tbody');
  const viewMap = {
    'StitchCraft_SA_90_Day_Master_Strategy.md': ['md', 'strategy'],
    'kit/The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf': ['pdf', 'kit'],
    'kit/Guesthouse_Textile_Management_Workbook_ZAR.xlsx': ['xlsx', 'kit_xlsx'],
    'kit/Free_Sample_Overberg_Room_Textile_Audit.pdf': ['pdf', 'free'],
    'operations/StitchCraft_SA_Master_Operations_System.xlsx': ['xlsx', 'ops_xlsx'],
    'operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf': ['pdf', 'ops'],
    'operations/StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf': ['pdf', 'phone_pdf'],
    'operations/WhatsApp_Business_and_Paystack_Setup_Copy.md': ['md', 'whatsapp'],
    'templates/05_AI_Operating_Procedure_and_Prompts.md': ['md', 'ai_sop'],
    'templates/04_Free_Sample_Guesthouse_Room_Textile_Checklist.md': ['md', 'checklist_md'],
  };
  tbody.innerHTML = APP_DATA.downloads.map(d => {
    const [rel, title, cat] = d;
    const vm = viewMap[rel];
    const viewBtn = vm ? `<button class="btn outline" style="margin-right:6px;" onclick="openViewerTarget('${vm[0]}','${vm[1]}')">View Here</button>` : '';
    return `<tr>
      <td><span class="tag">${cat}</span></td>
      <td><b>${title}</b></td>
      <td><code>stitchcraft-sa/${rel}</code></td>
      <td style="white-space:nowrap;">${viewBtn}<a class="btn" href="download/${encodeURIComponent(rel)}" target="_blank" rel="noopener" download>Download</a></td>
    </tr>`;
  }).join('');
}

function renderPdf(key) {
  if (!APP_DATA.pdfs[key]) key = Object.keys(APP_DATA.pdfs)[0];
  if (!key) return;
  const pills = document.getElementById('pdf-pills');
  pills.innerHTML = Object.entries(APP_DATA.pdfs).map(([k, v]) =>
    `<button class="pill ${k === key ? 'active' : ''}" onclick="renderPdf('${k}')">${v.title} (${v.page_count}p)</button>`
  ).join('');
  const doc = APP_DATA.pdfs[key];
  document.getElementById('pdf-meta-bar').innerHTML = `
    <div><b>${doc.title}</b><br/><span style="font-size:0.84rem;color:var(--muted);">${doc.desc}</span></div>
    <a class="btn ochre" href="download/${encodeURIComponent(doc.rel_path)}" target="_blank" rel="noopener" download>Download Print-Ready PDF (${doc.page_count} Pages)</a>
  `;
  document.getElementById('pdf-pages-container').innerHTML = doc.pages.map((p, idx) => `
    <div class="pdf-page-wrap">
      <div class="pdf-page-caption"><span>${doc.title}</span><span>Page ${idx + 1} of ${doc.page_count}</span></div>
      <img src="${p}" alt="Page ${idx + 1}" loading="lazy"/>
    </div>
  `).join('');
}

function renderXlsx() {
  if (!APP_DATA.xlsx[curXlsx]) curXlsx = Object.keys(APP_DATA.xlsx)[0];
  if (!curXlsx) return;
  const xp = document.getElementById('xlsx-pills');
  xp.innerHTML = Object.entries(APP_DATA.xlsx).map(([k, v]) =>
    `<button class="pill ${k === curXlsx ? 'active' : ''}" onclick="curXlsx='${k}';curSheetIdx=0;renderXlsx()">${v.title}</button>`
  ).join('') + ` <a class="btn ochre" style="margin-left:auto;" href="download/${encodeURIComponent(APP_DATA.xlsx[curXlsx].rel_path)}" target="_blank" rel="noopener" download>Download .xlsx Workbook</a>`;

  const sheets = APP_DATA.xlsx[curXlsx].sheets;
  document.getElementById('sheet-tab-pills').innerHTML = sheets.map((s, i) =>
    `<button class="pill ${i === curSheetIdx ? 'active' : ''}" onclick="curSheetIdx=${i};renderXlsx()">Tab ${i + 1}: ${s.name}</button>`
  ).join('');

  const rows = sheets[curSheetIdx].rows;
  if (!rows.length) return;
  let htmlStr = '<table class="data-table"><tbody>';
  rows.forEach((r, rIdx) => {
    const tag = rIdx === 2 ? 'th' : 'td';
    htmlStr += '<tr>' + r.map(c => `<${tag}>${c.replace(/</g,'&lt;')}</${tag}>`).join('') + '</tr>';
  });
  htmlStr += '</tbody></table>';
  document.getElementById('sheet-table-wrap').innerHTML = htmlStr;
}

function renderMd(key) {
  const keys = Object.keys(APP_DATA.mds || {});
  if (!keys.length) {
    document.getElementById('md-pills').innerHTML = '';
    document.getElementById('md-actions').innerHTML = '';
    document.getElementById('md-container').innerHTML = '<p>No documents available.</p>';
    return;
  }
  if (!APP_DATA.mds[key]) key = keys[0];
  document.getElementById('md-pills').innerHTML = Object.entries(APP_DATA.mds).map(([k, v]) =>
    `<button class="pill ${k === key ? 'active' : ''}" onclick="renderMd('${k}')">${v.title}</button>`
  ).join('');
  const doc = APP_DATA.mds[key];
  document.getElementById('md-actions').innerHTML =
    `<a class="btn" href="download/${encodeURIComponent(doc.rel_path)}" download>Download Markdown File (${doc.rel_path})</a>`;
  document.getElementById('md-container').innerHTML = doc.html;
}

function zar(n) {
  return 'R ' + n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

function recalc() {
  const client = document.getElementById('c_client').value || 'Client';
  const ref = document.getElementById('c_ref').value || 'Q-2026-001';
  const desc = document.getElementById('c_desc').value || 'Custom Curtains';
  const tw = parseFloat(document.getElementById('c_tw').value) || 0;
  const drop = parseFloat(document.getElementById('c_drop').value) || 0;
  const full = parseFloat(document.getElementById('c_full').value) || 2.0;
  const fw = parseFloat(document.getElementById('c_fw').value) || 1370;
  const rep = parseFloat(document.getElementById('c_rep').value) || 0;
  const fcost = parseFloat(document.getElementById('c_fcost').value) || 0;
  const lcost = parseFloat(document.getElementById('c_lcost').value) || 0;
  const hw = parseFloat(document.getElementById('c_hw').value) || 0;
  const cour = parseFloat(document.getElementById('c_cour').value) || 0;
  const cons = parseFloat(document.getElementById('c_cons').value) || 0;
  const hrs = parseFloat(document.getElementById('c_hrs').value) || 1;
  const rate = parseFloat(document.getElementById('c_rate').value) || 220;
  const travel = parseFloat(document.getElementById('c_zone').value) || 0;

  const drops = Math.max(1, Math.ceil((tw * full) / fw));
  const rawCut = drop + 300;
  const cutLen = rep > 0 ? Math.ceil(rawCut / rep) * rep : rawCut;
  const faceM = Math.ceil(((drops * cutLen) / 1000) * 1.03 * 10) / 10;
  const lineM = Math.ceil(((drops * (drop + 220)) / 1000) * 10) / 10;
  const trueFull = ((drops * fw) / Math.max(1, tw)).toFixed(2);

  const rawMat = (faceM * fcost) + (lineM * lcost) + hw;
  const clientMat = rawMat * 1.15;
  const clientLog = cour + cons + travel;
  const clientLab = hrs * rate;
  const totalQuote = clientMat + clientLog + clientLab;
  const depositReq = clientMat + clientLog + (0.5 * clientLab);
  const finalBal = totalQuote - depositReq;
  const directOutlay = rawMat + clientLog;
  const gp = totalQuote - directOutlay;
  const gpPct = totalQuote > 0 ? (gp / totalQuote) * 100 : 0;
  const gpHr = gp / Math.max(0.5, hrs);

  document.getElementById('res_specs').innerHTML = `
    <b>Cutting &amp; Ordering Spec:</b><br/>
    &bull; Whole Drops Required: <b>${drops} drops</b> (True Fullness: <b>${trueFull}x</b>)<br/>
    &bull; Cut Drop Length: <b>${cutLen} mm</b><br/>
    &bull; Face Fabric to Order: <b>${faceM.toFixed(1)} m</b> | 3-Pass Lining: <b>${lineM.toFixed(1)} m</b>
  `;
  document.getElementById('res_money').innerHTML = `
    <div style="font-size:1.12rem;font-weight:800;color:var(--slate);">TOTAL QUOTE: ${zar(totalQuote)}</div>
    <div style="margin-top:4px;">&bull; <b>Deposit to Start (100% Mat + 50% Lab): ${zar(depositReq)}</b></div>
    <div>&bull; Balance on Handover: <b>${zar(finalBal)}</b></div>
  `;
  document.getElementById('res_profit').innerHTML = `
    <b>Owner Margin Check:</b><br/>
    &bull; Direct Cash Outlay: ${zar(directOutlay)} <i>(Covered + ${zar(depositReq - directOutlay)} cash buffer in deposit!)</i><br/>
    &bull; Gross Profit: <b>${zar(gp)} (${gpPct.toFixed(1)}%)</b> | Yield: <b>${zar(gpHr)} / hr</b>
  `;

  document.getElementById('wa_text').value =
`Hi ${client}, here is your StitchCraft SA quotation (${ref}) for: ${desc} (${tw}mm track x ${drop}mm drop, ${drops} full drops at ${trueFull}x fullness with coastal hardware).

• Materials, Lining & Coastal Hardware: ${zar(clientMat)}
• Craftsmanship, Steaming & Fitting: ${zar(clientLab)}
• Courier, Consumables & Route: ${zar(clientLog)}
TOTAL QUOTATION: ${zar(totalQuote)}

• Deposit to Book & Order Materials: ${zar(depositReq)}
• Balance on Completion/Installation: ${zar(finalBal)}

EFT Details: StitchCraft SA | Bank Zero Mutual Bank | Cheque Account | Acc: __BANK_ACC__ | Branch: __BANK_BRANCH__ | Ref: ${ref}.
Please WhatsApp POP here (+27 67 296 5711) to lock in your workshop slot! — Ian`;
}

function copyWa() {
  const el = document.getElementById('wa_text');
  el.select();
  navigator.clipboard.writeText(el.value);
  document.getElementById('copy_msg').textContent = 'Copied to clipboard!';
  setTimeout(() => { document.getElementById('copy_msg').textContent = ''; }, 2500);
}

fetch('api/manifest')
  .then(r => r.json())
  .then(data => {
    APP_DATA = data;
    renderDownloads();
    renderPdf('kit');
    renderXlsx();
    renderMd('strategy');
    recalc();
  });
</script>
</body>
</html>
"""


class StitchCraftHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # The hub page lives at /hub/ and uses relative URLs (api/manifest,
        # pages/..., download/...), so map /hub/<route> onto the root routes.
        for _route in ("/api/", "/pages/", "/download/"):
            if path.startswith("/hub" + _route):
                path = path[len("/hub"):]
                break

        # Public customer-facing website (static files in ./website)
        if path in ("/", "/index.html") or (
            path.lstrip("/").split("/")[0] in ("assets", "downloads", "styles.css", "app.js")
        ):
            rel = "index.html" if path in ("/", "/index.html") else urllib.parse.unquote(path.lstrip("/"))
            target = (WEBSITE_DIR / rel).resolve()
            if str(target).startswith(str(WEBSITE_DIR.resolve())) and target.is_file():
                data = target.read_bytes()
                ctype, _ = mimetypes.guess_type(str(target))
                if target.suffix in (".html", ".css", ".js"):
                    ctype = (ctype or "text/plain") + "; charset=utf-8"
                self.send_response(200)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(data)
                return

        if path == "/hub":
            self.send_response(301)
            self.send_header("Location", "/hub/")
            self.end_headers()
            return

        # Internal Owner Deliverable & Phone Download Hub
        if path in ("/hub/", "/hub/index.html"):
            body = (
                INDEX_HTML.replace("__BANK_ACC__", html.escape(_BANK["account"]))
                .replace("__BANK_BRANCH__", html.escape(_BANK["branch"]))
                .encode("utf-8")
            )
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/manifest":
            payload = json.dumps({
                "downloads": [d for d in DOWNLOAD_FILES if (ROOT / d[0]).is_file()],
                "pdfs": PDF_MANIFEST,
                "xlsx": XLSX_CACHE,
                "mds": MD_CACHE,
            }).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(payload)
            return

        if path.startswith("/pages/"):
            fname = os.path.basename(path)
            target = (PREVIEW_CACHE / fname).resolve()
            if target.parent == PREVIEW_CACHE.resolve() and target.is_file():
                data = target.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(data)
                return

        if path.startswith("/download/"):
            rel = urllib.parse.unquote(path[len("/download/"):])
            target = (ROOT / rel).resolve()
            if str(target).startswith(str(ROOT)) and target.is_file():
                data = target.read_bytes()
                ctype, _ = mimetypes.guess_type(str(target))
                self.send_response(200)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Disposition", f'attachment; filename="{target.name}"')
                self.send_header("Content-Length", str(len(data)))
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(data)
                return

        self.send_response(404)
        self.end_headers()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    server = HTTPServer(("0.0.0.0", port), StitchCraftHandler)
    print(f"StitchCraft SA website on http://0.0.0.0:{port}/  ·  Owner Hub on /hub/", flush=True)
    server.serve_forever()

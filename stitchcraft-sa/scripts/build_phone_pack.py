#!/usr/bin/env python3
"""
Builds Android phone-ready deliverables so nothing requires a Markdown viewer:
1. stitchcraft-sa/operations/StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf
2. stitchcraft-sa/operations/StitchCraft_SA_Offline_Phone_Quoter.html (100% standalone offline mobile tool)
3. stitchcraft-sa/StitchCraft_SA_Complete_Phone_Pack.zip (Single-tap complete phone download)
"""
import os
import zipfile
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

C_SLATE = colors.HexColor("#1E3A4C")
C_SLATE_MID = colors.HexColor("#2E556E")
C_OCHRE = colors.HexColor("#B86B35")
C_CREAM = colors.HexColor("#F8F6F1")
C_ICE = colors.HexColor("#EAF1F5")
C_GREEN_BG = colors.HexColor("#E8F5E9")
C_TEXT = colors.HexColor("#1E293B")
C_MUTED = colors.HexColor("#475569")
C_BORDER = colors.HexColor("#CBD5E1")

PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - 30 * mm

styles = getSampleStyleSheet()
S_H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=C_SLATE_MID, spaceBefore=6, spaceAfter=4)
S_BODY = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=9.0, leading=12.8, textColor=C_TEXT, spaceAfter=4)
S_TH = ParagraphStyle("TH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white)
S_TD = ParagraphStyle("TD", parent=styles["Normal"], fontName="Helvetica", fontSize=8.4, leading=11.5, textColor=C_TEXT)


def bar(tag, title):
    p = Paragraph(f"<font color='#F8F6F1' size='8'><b>{tag}</b></font><br/><font color='#FFFFFF' size='12.5'><b>{title}</b></font>", S_BODY)
    t = Table([[p]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_SLATE),
        ("LINEBELOW", (0, 0), (-1, -1), 2.5, C_OCHRE),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def box(title, body_html, bg=C_CREAM, accent=C_OCHRE):
    p = Paragraph(f"<b><font color='{accent.hexval()}'>{title}</font></b><br/>{body_html}", S_TD)
    t = Table([[p]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, accent),
        ("BOX", (0, 0), (-1, -1), 0.5, C_BORDER),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def tbl(headers, rows, widths):
    data = [[Paragraph(h, S_TH) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), S_TD) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), C_SLATE),
        ("GRID", (0, 0), (-1, -1), 0.5, C_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), C_CREAM))
    t.setStyle(TableStyle(cmds))
    return t


def build_phone_setup_pdf():
    out = "stitchcraft-sa/operations/StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf"
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                            title="StitchCraft SA — Android Phone Setup, WhatsApp Scripts & AI Prompts")
    story = []

    # PAGE 1: WHATSAPP BUSINESS PROFILE & 6 CATALOGUE CARDS
    story.append(bar("ANDROID PHONE COPY-PASTE GUIDE — PAGE 1", "WhatsApp Business Profile, Greeting & 6 Service Catalogue Cards"))
    story.append(Spacer(1, 3 * mm))
    story.append(box(
        "WHATSAPP BUSINESS PROFILE (+27 67 296 5711 | Click-to-Chat: https://wa.me/27672965711)",
        "<b>Description:</b> Practical curtains, detachable 3-pass coastal blockout linings, Roman blinds, cushion covers &amp; neat alterations. "
        "Based in Bredasdorp (by appointment) with a weekly Thursday coastal route to Arniston, Struisbaai &amp; L'Agulhas. Clear written quotes.<br/>"
        "<b>Hours:</b> Mon–Fri 08:00–17:00 | Sat 08:00–13:00 &nbsp;|&nbsp; <b>Labels:</b> 1-New Enquiry, 2-Quoted, 3-In Production, 4-Completed<br/>"
        "<b>Auto-Greeting:</b> Hi! Thanks for messaging StitchCraft SA in Bredasdorp (Ian here). For a fast estimate, please send: "
        "(1) Your Town, (2) A quick photo of the window/item, and (3) Rough width x drop. <i>(Guesthouse host? Reply CHECKLIST for our free 2-page Room Curtain Audit!)</i>",
        bg=C_ICE, accent=C_SLATE
    ))
    story.append(Spacer(1, 3 * mm))
    cat_rows = [
        ["1. Detachable 3-Pass Blockout Retrofit", "From R220/drop + lining", "Stop 05:15 summer glare without buying new curtains. Softened coastal 3-pass lining on separate washable tape + nylon hooks — saves ~60%."],
        ["2. Custom Curtains (Home & B&B)", "Quoted to Window Size", "Taped, Pinch-Pleat, or Wave curtains sewn with UV-bonded polyester thread, mitred weighted corners & coastal-safe hardware."],
        ["3. Roman Blinds & Re-Cording", "Re-cord R350+ | New R950+", "Crisp lined Roman blinds for kitchens, bathrooms & cottages — plus 48-hour re-cording and wall safety cleat upgrades."],
        ["4. Store-Bought Curtain Upgrades", "From R130 / standard drop", "Bought ready-made curtains at Sheet Street or Pep Home? Neat deep hems, seamless width-joining & steam pressing."],
        ["5. Indoor & Stoep Zipped Cushions", "Scatters R180+ | Bench R480+", "Overlocked, piped or box-gusseted cushion covers with heavy-duty non-corroding nylon coil zips."],
        ["6. 48-Hr Hospitality Repairs & Alterations", "Repairs R250+ | Alt R120+", "Priority 48-hr zip/hem/blind fixes between guest check-outs + Tue/Fri appointment clothing alterations."],
    ]
    story.append(tbl(["Catalogue Title", "Guide Price", "Copy-Paste Description"], cat_rows, [48 * mm, 36 * mm, 96 * mm]))
    story.append(PageBreak())

    # PAGE 2: 6 WHATSAPP QUICK REPLIES + PAYSTACK LISTING
    story.append(bar("ANDROID PHONE COPY-PASTE GUIDE — PAGE 2", "Six WhatsApp Slash Quick Replies (Incl. Bank Zero EFT) & Paystack Copy"))
    story.append(Spacer(1, 3 * mm))
    qr_rows = [
        ["<b>/measure</b>", "For a quick WhatsApp estimate before a site measure, please measure the full curtain track width end-to-end (not just the glass!) and the drop from top of track to floor/sill in mm, plus 1 straight-on photo. (I'll re-verify with a steel tape before cutting custom fabric!)"],
        ["<b>/route</b>", "Good news — I run a Shared Thursday Coastal Route through Arniston, Struisbaai, and L'Agulhas (09:00–13:30). When booked onto Thursday's run by Wednesday 16:00, there is NO solo call-out fee! Shall I book you in for Thursday morning?"],
        ["<b>/deposit</b>", "Thank you! To book your workshop slot and order materials, your deposit is <b>[R XXXX]</b> (100% materials/hardware + 50% labour), with <b>[R XXXX]</b> payable on handover.<br/><b>EFT Details:</b> StitchCraft SA | <b>Bank Zero Mutual Bank</b> | Cheque Account | Acc No: <b>80204404903</b> | Branch: <b>888000</b> | Ref: <b>[Quote #]</b>. Please WhatsApp POP here (+27 67 296 5711)!"],
        ["<b>/checklist</b>", "<i>(Attach Free_Sample_Overberg_Room_Textile_Audit.pdf)</i> Here is your free copy of The Overberg Guesthouse 15-Minute Room Curtain &amp; Soft-Furnishing Audit. Whenever a room needs blockout linings, blind re-cording, or nylon hooks, send me a photo here!"],
        ["<b>/ready</b>", "Good day [Name]! Your StitchCraft SA order ([Job #]) is finished, steamed, and checked. The completion balance is [R XXXX] (Instant EFT or Cash on handover). Does [Day &amp; Time] suit you for [collection / installation]?"],
        ["<b>/review</b>", "Thank you again for your payment and for supporting StitchCraft SA in Bredasdorp! Honest local reviews help neighbours and guesthouses hire with confidence. Would you mind sharing a quick 30-second note here: [GBP Link]? Many thanks — Ian."],
    ]
    story.append(tbl(["Shortcut", "Exact Message Text (Long-Press on Phone to Copy)"], qr_rows, [24 * mm, 156 * mm]))
    story.append(Spacer(1, 3 * mm))
    story.append(box(
        "PAYSTACK STOREFRONT DIGITAL PRODUCT SETUP (paystack.com/za — R0 Monthly Fee)",
        "<b>Product Title:</b> The Guesthouse Textile Management Kit (South African Edition) &nbsp;|&nbsp; <b>Price:</b> R195 (Pilot) / R295 (Standard)<br/>"
        "<b>File to Upload:</b> <code>Guesthouse_Textile_Management_Kit_Paystack_Bundle.zip</code><br/>"
        "<b>Summary Copy:</b> Practical 12-page SA Field Guide + 4-tab ZAR Excel/Sheets Workbook for independent guesthouses &amp; holiday rentals. "
        "Includes TGCSA grading rules, foolproof mm window measuring diagrams, coastal 3-pass lining specs, English/Afrikaans laundry wall cards, "
        "stain rescue guide, quote fullness comparator, and a <b>100% R295 Rebate Voucher</b> on your first StitchCraft SA order &gt;= R2,500!",
        bg=C_GREEN_BG, accent=C_SLATE
    ))
    story.append(PageBreak())

    # PAGE 3: PHONE-FIRST AI SOP & 4 COPY-PASTE MOBILE PROMPTS
    story.append(bar("ANDROID PHONE COPY-PASTE GUIDE — PAGE 3", "Phone-First AI Operating Rules & 4 Ready-to-Paste Mobile Prompts"))
    story.append(Spacer(1, 3 * mm))
    story.append(box(
        "POPIA & HUMAN-IN-THE-LOOP GOLDEN RULES",
        "1. Turn OFF 'Improve the model for everyone' in ChatGPT/Gemini settings. &nbsp;2. NEVER paste client surnames, residential street addresses, IDs, or bank POPs into AI (use <code>Job SC-014, Arniston</code>). &nbsp;3. Re-verify every fabric drop and Rand total before tapping Send!",
        bg=C_CREAM, accent=C_OCHRE
    ))
    story.append(Spacer(1, 3 * mm))
    ai_rows = [
        ["<b>Prompt 1:<br/>Voice Note to Draft Quote</b>",
         "You are the commercial operations assistant for StitchCraft SA in Bredasdorp. Do NOT invent prices. Check arithmetic step-by-step. "
         "Job [SC-XXX]: Service=[Curtains/Roman/Cushions], Track Width=[XXXX]mm, Finished Drop=[XXXX]mm, Fullness=[2.1]x, Usable Roll Width=[1370]mm, "
         "Pattern Repeat=[0]mm, Hem+Header=[300]mm. Face Fabric=R[XXX]/m, 3-Pass Lining=R[XXX]/m, Hardware=R[XXX], Courier=R[XXX], Hours=[X.X] at R[220]/hr, "
         "Route Fee=R[75]. Calculate: (1) Whole drops rounded UP, (2) Total face &amp; lining metres (+3% safety), (3) Quote total with 15% material margin + R65 consumables, "
         "(4) Deposit (100% materials/courier/route + 50% labour), and (5) A polite WhatsApp message with Bank Zero Acc 80204404903 (Br 888000) &amp; +27 67 296 5711."],
        ["<b>Prompt 2:<br/>Workshop Job Card</b>",
         "Convert this approved quote for Job [SC-XXX] into a 1-page Workshop Cutting &amp; Coastal QC Checklist: [Paste dimensions &amp; spec]. "
         "Include exact cut drop length, number of drops, grain check, lining cut drop, coastal nylon hooks check, double mitred hem check, and steaming sign-off."],
        ["<b>Prompt 3:<br/>Local Facebook Post</b>",
         "Write a credible, practical 110-word Facebook post for StitchCraft SA (Bredasdorp, serving Overberg). Completed today: [describe job &amp; town]. "
         "Problem solved: [e.g. 05:15 sun glare / store-bought curtains too long]. Tone: down-to-earth craftsman, zero luxury clichés. End with: WhatsApp a window photo to Ian on +27 67 296 5711."],
        ["<b>Prompt 4:<br/>Friday 5-Min KPI Check</b>",
         "StitchCraft SA weekly numbers: Enquiries=[X], Quotes=[X], Won=[X], Cash In=R[XXXX], Direct Job Costs=R[XXXX], Billable Hours=[XX], Unpaid Completed=R[XXXX]. "
         "Give me 3 bullets: (1) Realised gross profit per hour, (2) My #1 cash bottleneck this week, and (3) One concrete action for Monday morning."],
    ]
    story.append(tbl(["Prompt Name", "Copy-Paste Prompt Text for ChatGPT / Gemini / Claude Android App"], ai_rows, [38 * mm, 142 * mm]))

    doc.build(story)
    print(f"Saved {out}")


def build_offline_phone_html():
    out = "stitchcraft-sa/operations/StitchCraft_SA_Offline_Phone_Quoter.html"
    html_content = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1"/>
<title>StitchCraft SA — Offline Phone Quoter & Scripts</title>
<style>
  :root { --slate:#1E3A4C; --ochre:#B86B35; --cream:#F8F6F1; --green:#1E8449; --border:#CBD5E1; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:#F1F5F9; color:#1E293B; }
  header { background:var(--slate); color:#fff; padding:14px 16px; border-bottom:4px solid var(--ochre); }
  header h1 { margin:0; font-size:1.1rem; }
  header p { margin:3px 0 0; font-size:0.78rem; color:#CBD5E1; }
  .tabs { display:flex; background:#fff; border-bottom:1px solid var(--border); position:sticky; top:0; z-index:10; }
  .tab { flex:1; padding:12px 6px; text-align:center; font-weight:700; font-size:0.82rem; border:none; background:#fff; color:#475569; border-bottom:3px solid transparent; }
  .tab.active { color:var(--slate); border-bottom-color:var(--ochre); }
  .panel { display:none; padding:14px; max-width:640px; margin:0 auto; }
  .panel.active { display:block; }
  .card { background:#fff; border:1px solid var(--border); border-radius:8px; padding:14px; margin-bottom:12px; }
  label { display:block; font-size:0.78rem; font-weight:700; color:var(--slate); margin:8px 0 3px; }
  input, select, textarea { width:100%; padding:10px; font-size:0.95rem; border:1px solid var(--border); border-radius:6px; background:#FEF9E7; font-weight:600; }
  textarea { background:#fff; font-weight:400; min-height:150px; font-size:0.84rem; }
  .row2 { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
  .res { background:var(--cream); border-left:4px solid var(--slate); padding:10px 12px; border-radius:6px; margin-top:10px; font-size:0.88rem; }
  .res.dep { background:#E8F5E9; border-left-color:var(--green); }
  .btn { display:block; width:100%; padding:12px; margin-top:8px; border:none; border-radius:6px; background:var(--ochre); color:#fff; font-weight:700; font-size:0.92rem; text-align:center; text-decoration:none; cursor:pointer; }
  .btn.slate { background:var(--slate); }
  .script-box { background:var(--cream); padding:10px; border-radius:6px; font-size:0.83rem; white-space:pre-wrap; border:1px solid var(--border); }
  .toast { position:fixed; bottom:18px; left:50%; transform:translateX(-50%); background:#1E8449; color:#fff; padding:8px 18px; border-radius:20px; font-size:0.85rem; font-weight:700; display:none; }
</style>
</head>
<body>
<header>
  <h1>StitchCraft SA — Offline Phone Tool</h1>
  <p>Works 100% Offline | WhatsApp: +27 67 296 5711 | Bank Zero: 80204404903 (Br: 888000)</p>
</header>
<div class="tabs">
  <button class="tab active" onclick="go('q',this)">1. Quote Calc</button>
  <button class="tab" onclick="go('s',this)">2. WA Replies</button>
  <button class="tab" onclick="go('a',this)">3. AI Prompts</button>
</div>

<div id="p-q" class="panel active">
  <div class="card">
    <div class="row2">
      <div><label>Client Name</label><input id="cl" value="Client" oninput="calc()"/></div>
      <div><label>Quote #</label><input id="rf" value="Q-2026-001" oninput="calc()"/></div>
    </div>
    <label>Item / Room Description</label>
    <input id="ds" value="Lined Coastal Curtains" oninput="calc()"/>
    <div class="row2">
      <div><label>Track Width (mm)</label><input type="number" id="tw" value="2600" oninput="calc()"/></div>
      <div><label>Finished Drop (mm)</label><input type="number" id="dr" value="2220" oninput="calc()"/></div>
    </div>
    <div class="row2">
      <div>
        <label>Fullness</label>
        <select id="fl" onchange="calc()">
          <option value="2.0">2.0x Tape/Wave</option>
          <option value="2.1" selected>2.1x B&amp;B Tape</option>
          <option value="2.3">2.3x Pinch Pleat</option>
          <option value="1.05">1.05x Roman Blind</option>
        </select>
      </div>
      <div><label>Roll Usable W (mm)</label><input type="number" id="fw" value="1370" oninput="calc()"/></div>
    </div>
    <div class="row2">
      <div><label>Face Fabric R/m (0=CMT)</label><input type="number" id="fc" value="185" oninput="calc()"/></div>
      <div><label>3-Pass Lining R/m</label><input type="number" id="lc" value="115" oninput="calc()"/></div>
    </div>
    <div class="row2">
      <div><label>Hardware / Track / Zip (R)</label><input type="number" id="hw" value="420" oninput="calc()"/></div>
      <div><label>Courier + Thread (R)</label><input type="number" id="co" value="205" oninput="calc()"/></div>
    </div>
    <div class="row2">
      <div><label>Bench + Fit Hours</label><input type="number" step="0.5" id="hr" value="7.5" oninput="calc()"/></div>
      <div><label>Hourly Rate (R)</label><input type="number" id="rt" value="220" oninput="calc()"/></div>
    </div>
    <label>Overberg Travel Zone (SARS R4.95/km)</label>
    <select id="zn" onchange="calc()">
      <option value="0">Bredasdorp Town (R0)</option>
      <option value="75" selected>Shared Thursday Coastal Route (R75)</option>
      <option value="160">Dedicated Napier 32km RT (R160)</option>
      <option value="240">Dedicated Arniston 48km RT (R240)</option>
      <option value="295">Dedicated Struisbaai 60km RT (R295)</option>
      <option value="345">Dedicated L'Agulhas 70km RT (R345)</option>
    </select>

    <div class="res" id="out_spec"></div>
    <div class="res dep" id="out_tot"></div>
    <label>WhatsApp Quote Message (Tap Button to Copy):</label>
    <textarea id="wa_msg" readonly></textarea>
    <button class="btn" onclick="cp(document.getElementById('wa_msg').value)">Copy Quote to Clipboard</button>
  </div>
</div>

<div id="p-s" class="panel" id="scripts_list"></div>
<div id="p-a" class="panel" id="ai_list"></div>
<div class="toast" id="toast">Copied!</div>

<script>
const SCRIPTS = [
  ["/deposit — Bank Zero Deposit Request", "Thank you! To book your workshop slot and order materials, our standard deposit is R [XXXX] (covering 100% of fabric/lining/hardware + 50% of workshop labour), with the remaining R [XXXX] payable via Instant EFT or Cash on handover.\n\nEFT Details:\n• Account: StitchCraft SA\n• Bank: Bank Zero Mutual Bank\n• Type: Cheque Account\n• Acc No: 80204404903\n• Branch: 888000\n• Ref: [Quote #]\n\nPlease WhatsApp POP here (+27 67 296 5711) and I'll confirm your completion date! — Ian"],
  ["/measure — Fast Remote Window Estimate", "For a quick WhatsApp estimate before a site measure, please measure the full curtain track width end-to-end (not just the glass!) and the drop from top of track to floor/sill in millimetres (mm), plus 1 straight-on photo. (I'll re-verify with a steel tape on site before cutting any custom fabric!)"],
  ["/route — Shared Thursday Coastal Route", "Good news — I run a Shared Thursday Coastal Route through Arniston, Struisbaai, and L'Agulhas between 09:00 and 13:30. When booked onto Thursday's run by Wednesday 16:00, there is no solo call-out fee! Shall I pencil you in for Thursday morning?"],
  ["/ready — Job Finished & Balance Notice", "Good day [Name]! Your StitchCraft SA order ([Job #]) is finished, steamed, and checked. The completion balance is R [XXXX] (Instant EFT or Cash on handover). Does [Day & Time] suit you for [collection / installation]?"],
  ["Tuesday Recurring Coastal Post (Facebook/Status)", "THURSDAY COASTAL ROUTE NOTICE: I'll be in Arniston, Struisbaai, and L'Agulhas this Thursday (09:00–13:30) for curtain/blind measurements, repaired drop-offs, and guesthouse checks — no solo call-out fee when booked onto Thursday's shared route. WhatsApp Ian on +27 67 296 5711 by Wednesday 16:00."]
];

const PROMPTS = [
  ["Prompt 1: Voice Note -> Draft Quote", "You are the commercial operations assistant for StitchCraft SA in Bredasdorp. Do NOT invent prices. Check arithmetic step-by-step.\nJob [SC-XXX]: Service=[Curtains/Roman/Cushions], Track Width=[XXXX]mm, Finished Drop=[XXXX]mm, Fullness=[2.1]x, Usable Roll Width=[1370]mm, Hem+Header=[300]mm. Face Fabric=R[XXX]/m, 3-Pass Lining=R[XXX]/m, Hardware=R[XXX], Courier=R[XXX], Hours=[X.X] at R[220]/hr, Route=R[75].\nCalculate: (1) Whole drops rounded UP, (2) Total face & lining metres (+3% safety), (3) Quote total with 15% material margin + R65 consumables, (4) Deposit (100% materials/courier/route + 50% labour), and (5) Polite WhatsApp quote with Bank Zero Acc 80204404903 (Br 888000) & +27 67 296 5711."],
  ["Prompt 2: Approved Quote -> Cutting Job Card", "Convert this approved quote for Job [SC-XXX] into a 1-page Workshop Cutting & Coastal QC Checklist: [Paste spec]. Include exact cut drop, whole drops, grain check, lining cut drop, coastal nylon hooks check, mitred corner hem check, and steaming sign-off."],
  ["Prompt 3: Before/After Photo -> Facebook Post", "Write a credible, practical 110-word Facebook post for StitchCraft SA (Bredasdorp, serving Overberg). Completed: [job & town]. Problem solved: [05:15 glare / long store-bought curtains]. Craftsman tone, zero luxury clichés. End with: WhatsApp a window photo to Ian on +27 67 296 5711."],
  ["Prompt 4: Friday 5-Min KPI Check", "StitchCraft SA weekly numbers: Enquiries=[X], Quotes=[X], Won=[X], Cash In=R[XXXX], Direct Job Costs=R[XXXX], Billable Hours=[XX], Unpaid=R[XXXX]. Give 3 bullets: (1) Realised GP/hr, (2) #1 cash bottleneck, (3) One Monday morning action."]
];

function go(k, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
  document.getElementById('p-' + k).classList.add('active');
  btn.classList.add('active');
}

function cp(txt) {
  navigator.clipboard.writeText(txt);
  const t = document.getElementById('toast');
  t.style.display = 'block';
  setTimeout(() => t.style.display = 'none', 1800);
}

function fmt(n) { return 'R ' + n.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

function calc() {
  const cl = document.getElementById('cl').value || 'Client';
  const rf = document.getElementById('rf').value || 'Q-001';
  const ds = document.getElementById('ds').value || 'Curtains';
  const tw = +document.getElementById('tw').value || 0;
  const dr = +document.getElementById('dr').value || 0;
  const fl = +document.getElementById('fl').value || 2.0;
  const fw = +document.getElementById('fw').value || 1370;
  const fc = +document.getElementById('fc').value || 0;
  const lc = +document.getElementById('lc').value || 0;
  const hw = +document.getElementById('hw').value || 0;
  const co = +document.getElementById('co').value || 0;
  const hr = +document.getElementById('hr').value || 1;
  const rt = +document.getElementById('rt').value || 220;
  const zn = +document.getElementById('zn').value || 0;

  const drops = Math.max(1, Math.ceil((tw * fl) / fw));
  const cut = dr + 300;
  const fm = Math.ceil(((drops * cut) / 1000) * 1.03 * 10) / 10;
  const lm = Math.ceil(((drops * (dr + 220)) / 1000) * 10) / 10;
  const tf = ((drops * fw) / Math.max(1, tw)).toFixed(2);

  const rawMat = (fm * fc) + (lm * lc) + hw;
  const cMat = rawMat * 1.15;
  const cLog = co + zn;
  const cLab = hr * rt;
  const tot = cMat + cLog + cLab;
  const dep = cMat + cLog + 0.5 * cLab;
  const bal = tot - dep;
  const gp = tot - (rawMat + cLog);

  document.getElementById('out_spec').innerHTML =
    `<b>${drops} drops</b> (${tf}x fullness) | Cut: <b>${cut}mm</b><br/>Order Face: <b>${fm.toFixed(1)}m</b> | Lining: <b>${lm.toFixed(1)}m</b> | GP: <b>${fmt(gp)}</b> (${fmt(gp/Math.max(0.5,hr))}/hr)`;
  document.getElementById('out_tot').innerHTML =
    `<div style="font-size:1.1rem;font-weight:800;">TOTAL QUOTE: ${fmt(tot)}</div><b>Deposit (Start): ${fmt(dep)}</b> | Balance: <b>${fmt(bal)}</b>`;

  document.getElementById('wa_msg').value =
`Hi ${cl}, here is your StitchCraft SA quote (${rf}) for: ${ds} (${tw}mm x ${dr}mm, ${drops} full drops at ${tf}x fullness).

• Materials, Lining & Coastal Hardware: ${fmt(cMat)}
• Craftsmanship, Steaming & Fitting: ${fmt(cLab)}
• Courier, Consumables & Route: ${fmt(cLog)}
TOTAL QUOTATION: ${fmt(tot)}

• Deposit to Book & Order: ${fmt(dep)}
• Balance on Completion: ${fmt(bal)}

EFT: StitchCraft SA | Bank Zero Mutual Bank | Cheque | Acc: 80204404903 | Branch: 888000 | Ref: ${rf}
WhatsApp POP to +27 67 296 5711 to lock in your slot! — Ian`;
}

document.getElementById('p-s').innerHTML = SCRIPTS.map((s, i) =>
  `<div class="card"><b>${s[0]}</b><div class="script-box" style="margin-top:6px;">${s[1]}</div><button class="btn slate" onclick="cp(SCRIPTS[${i}][1])">Copy Text</button></div>`
).join('');

document.getElementById('p-a').innerHTML = PROMPTS.map((p, i) =>
  `<div class="card"><b>${p[0]}</b><div class="script-box" style="margin-top:6px;">${p[1]}</div><button class="btn slate" onclick="cp(PROMPTS[${i}][1])">Copy AI Prompt</button></div>`
).join('');

calc();
</script>
</body>
</html>
"""
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Saved {out}")


def build_master_phone_zip():
    out_zip = "stitchcraft-sa/StitchCraft_SA_Complete_Phone_Pack.zip"
    entries = [
        ("stitchcraft-sa/operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf", "01_PDFs_Ready_for_Phone/01_Day1_Rate_Card_Terms_Agency_Flyers.pdf"),
        ("stitchcraft-sa/operations/StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf", "01_PDFs_Ready_for_Phone/02_WhatsApp_Setup_Scripts_and_AI_Prompts.pdf"),
        ("stitchcraft-sa/kit/Free_Sample_Overberg_Room_Textile_Audit.pdf", "01_PDFs_Ready_for_Phone/03_Free_Lead_Magnet_2Page_Room_Audit.pdf"),
        ("stitchcraft-sa/kit/The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf", "01_PDFs_Ready_for_Phone/04_Guesthouse_Textile_Management_Kit_12p.pdf"),
        ("stitchcraft-sa/operations/StitchCraft_SA_Offline_Phone_Quoter.html", "02_Offline_Phone_Quoter_App/StitchCraft_SA_Offline_Phone_Quoter.html"),
        ("stitchcraft-sa/operations/StitchCraft_SA_Master_Operations_System.xlsx", "03_Google_Sheets_Workbooks/StitchCraft_SA_Master_Operations_System.xlsx"),
        ("stitchcraft-sa/kit/Guesthouse_Textile_Management_Workbook_ZAR.xlsx", "03_Google_Sheets_Workbooks/Guesthouse_Textile_Management_Workbook_ZAR.xlsx"),
        ("stitchcraft-sa/kit/Guesthouse_Textile_Management_Kit_Paystack_Bundle.zip", "04_Paystack_Storefront_Upload/Guesthouse_Textile_Management_Kit_Paystack_Bundle.zip"),
        ("stitchcraft-sa/StitchCraft_SA_90_Day_Master_Strategy.md", "05_Master_Strategy_and_CSVs/StitchCraft_SA_90_Day_Master_Strategy.md"),
        ("stitchcraft-sa/templates/01_Customer_CRM_and_Job_Tracker.csv", "05_Master_Strategy_and_CSVs/01_Customer_CRM_and_Job_Tracker.csv"),
        ("stitchcraft-sa/templates/02_Quote_and_Margin_Calculator.csv", "05_Master_Strategy_and_CSVs/02_Quote_and_Margin_Calculator.csv"),
        ("stitchcraft-sa/templates/03_Weekly_KPI_Dashboard.csv", "05_Master_Strategy_and_CSVs/03_Weekly_KPI_Dashboard.csv"),
    ]
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for src, arc in entries:
            zf.write(src, arc)
    print(f"Saved {out_zip} ({os.path.getsize(out_zip) // 1024} KB)")


if __name__ == "__main__":
    build_phone_setup_pdf()
    build_offline_phone_html()
    build_master_phone_zip()

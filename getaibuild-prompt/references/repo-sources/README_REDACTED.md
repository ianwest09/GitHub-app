# StitchCraft SA — 90-Day Execution & Digital Product Workspace

Complete strategic, financial, operational, and customer-facing asset suite for **StitchCraft SA** (Bredasdorp & Overberg, Western Cape) and **_The Guesthouse Textile Management Kit (South African Edition)_**.

## 🔒 Private / paid files (not in this public repo)

These files are **kept out of GitHub** (git-ignored) so the paid Kit can't be downloaded for free. Master copies are in the owner's private Google Drive folder **"StitchCraft SA - PRIVATE Paid Kit, Owner & Bank Files"**:

- `kit/The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf` (paid Kit PDF)
- `kit/Guesthouse_Textile_Management_Workbook_ZAR.xlsx` (paid Kit workbook)
- `kit/Guesthouse_Textile_Management_Kit_Paystack_Bundle.zip` (Paystack upload bundle)
- `StitchCraft_SA_Complete_Phone_Pack.zip` (owner phone pack, which includes the Kit)
- `scripts/build_kit_pdfs.py`, `scripts/build_workbooks.py`, `scripts/build_phone_pack.py` (generators that rebuild the Kit)
- **Owner files containing bank details:** `operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf`, `operations/StitchCraft_SA_Master_Operations_System.xlsx`, `operations/StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf`, `operations/StitchCraft_SA_Offline_Phone_Quoter.html`, `operations/WhatsApp_Business_and_Paystack_Setup_Copy.md`
- `private_bank_details.json` (local only, `{"account": "...", "branch": "..."}`): `preview_server.py` reads your EFT details from this file (or from the `STITCHCRAFT_BANK_ACCOUNT` / `STITCHCRAFT_BANK_BRANCH` env vars), so no bank numbers are stored in the code

To work on them, download them from Drive into the paths above. Git will keep ignoring them.

## Folder & Deliverable Index

### 1. Master 90-Day Strategy (`StitchCraft_SA_90_Day_Master_Strategy.md`)
- Full 16-deliverable strategic execution blueprint (30 Nov 2026 – 27 Feb 2027), verified Overberg competitor & hospitality prospect database, 3-scenario financial model (ZAR), 13-week action plan, 10 zero-ad-spend marketing campaigns, ready-to-use copy, phone-first AI architecture, and 90-day implementation checklist.

### 2. Customer-Facing Digital Product MVP (`kit/`; the paid files are private, see above)
- **`The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf`** *(12-page Print-Ready A4 Field Guide & Forms Pack)* — Complete R195/R295 commercial product featuring vector architectural measuring diagrams, TGCSA grading rules, coastal SA fabric/hardware specs, bilingual **English & Afrikaans** laundry-room care wall card, stain rescue matrix, quote comparator, ZAR maintenance budget, and Overberg R295 service rebate certificate.
- **`Guesthouse_Textile_Management_Workbook_ZAR.xlsx`** *(4-Tab Editable Excel / Google Sheets Workbook)* — Live-formula companion workbook (`1_Room_Asset_Register`, `2_Inspection_Repair_Scorer`, `3_Quote_Fullness_Comparator`, `4_Annual_ZAR_Budget`).
- **`Free_Sample_Overberg_Room_Textile_Audit.pdf`** *(2-page Standalone A4 Lead Magnet)* — Double-sided clipboard inspection sheet + measuring diagram ready for Bredasdorp copy-shop printing and WhatsApp `"CHECKLIST"` lead generation.

### 3. Owner Day-1 Commercial Operations Pack (`operations/` files are private, see above; `templates/` is public)
- **`operations/StitchCraft_SA_Master_Operations_System.xlsx`** *(5-Tab Owner Operating Workbook)* — Mobile-ready Google Sheets / Excel system:
  1. `1_CRM_Job_Tracker` (12-stage CRM, deposit gate & POPIA opt-in tracker)
  2. `2_Curtain_&_Quote_Calc` (Automatic drop count, pattern repeat, 15% material margin, SARS R4.95/km travel & **100% Materials + 50% Labour Deposit** calculator)
  3. `3_Printable_Client_Quote` (Auto-populated A4 client quote/invoice ready to Save-as-PDF)
  4. `4_Workshop_Job_Card` (Bench cutting & coastal QC checklist)
  5. `5_Weekly_KPI_Dashboard` (13-week dashboard reconciled to the Realistic R68,030 cash / R46,347 GP plan)
- **`operations/StitchCraft_SA_Day1_Commercial_Toolkit.pdf`** *(4-page Owner & B2B Field Pack)* — 2026/27 ZAR Rate Card, CMT & Deposit Legal Terms, POPIA Section 69 (Form 4) Single-Approach Consent Template, 1-Page Holiday-Letting Agency Preferred Partner Proposal, and Dual-Up Print-Ready A5 Intro Flyers (2 per A4 sheet).
- **`operations/WhatsApp_Business_and_Paystack_Setup_Copy.md`** — Copy-paste WhatsApp Business profile, 6 Catalogue cards, 6 Quick Replies (`/measure`, `/route`, `/deposit`, `/checklist`, `/ready`, `/review`), and Paystack Storefront sales page copy.
- **`templates/01..05`** — Lightweight CSV and Markdown versions including `05_AI_Operating_Procedure_and_Prompts.md`.

### 4. Reproducible Generator Scripts (`scripts/`, private, see above)
- `build_workbooks.py`, `build_kit_pdfs.py` and `build_phone_pack.py`: Update phone numbers or banking details once and regenerate all `.xlsx` and `.pdf` deliverables cleanly.

## Brand / Logo (`brand/`)

The StitchCraft logo supplied by Ian (`stitchcraft-logo-original.jpg`), traced into crisp vectors.

| File | Use |
|---|---|
| `stitchcraft-logo.svg` / `stitchcraft-mark.svg` / `stitchcraft-wordmark.svg` | Master vectors: full logo, needle-and-thread mark only, wordmark only |
| `stitchcraft-logo-black.png` / `stitchcraft-logo-white.png` | High-res transparent PNGs for flyers, labels and documents |
| `stitchcraft-logo-print.png` | Compact logo used inside the PDFs |
| `stitchcraft-profile-1080.png` | WhatsApp Business / Facebook / Google Business profile picture |
| `trace_logo.py`, `build_brand_assets.py` | Rebuild everything above, plus `website/assets/brand/` (favicons, header/footer logos, 1200×630 link-preview image). Needs `pip install potracer` |

## Live Customer Website (`website/`)

A mobile-first public website for StitchCraft SA and *The Guesthouse Textile Management Kit*. It is plain static HTML/CSS/JS with no build step and no external dependencies.

| File | Purpose |
|---|---|
| `website/index.html` | Public site: services, hospitality room risk checker, budget & fabric-metre estimator (1-tap WhatsApp spec), Kit showcase with page previews, free audit PDF download, route/travel table, deposit/CMT/POPIA FAQ |
| `website/styles.css`, `website/app.js` | Styling and interactive logic (estimator, risk checker, kit page switcher) |
| `website/assets/` | Illustrative style images (clearly labelled on-site as *not* client jobs) + Kit page previews |
| `website/downloads/` | Free 2-page Room Textile Audit PDF (lead magnet) |

**Run locally / Arena preview:** `python stitchcraft-sa/preview_server.py` and then open:
- `/` for the public customer website
- `/hub/` for the internal Owner Deliverable & Phone Download Hub

**Free hosting:** upload the `website/` folder as-is to GitHub Pages, Netlify Drop or Vercel. The `/hub` link only works when you run `preview_server.py`.

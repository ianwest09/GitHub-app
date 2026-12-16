Build a complete, runnable, offline-first internal operations web app for StitchCraft SA, an owner-operated South African soft-furnishings workshop. This is NOT a marketing website. It is a private business control panel that Ian can run on an Android phone and desktop to manage and control the whole business: clients, enquiries, quotes/estimates, invoices, jobs, deposits, balances, documents, service pricing, travel, approvals and KPIs.

Use the attached files as the source of truth. I have attached a bundle containing:
- PROMPT.md (this prompt)
- README.md and business_settings.example.json
- knowledge/01_Business_Profile_and_Rules.md
- knowledge/02_Rate_Card_and_Standard_Terms_REDACTED.md
- knowledge/03_Quote_Calculator_Logic.md
- knowledge/04_Invoice_Maker_Feature_Reference.md
- knowledge/05_Client_Quote_PDF_Layout_Spec.md
- knowledge/06_Drive_Source_Manifest.md
- knowledge/07_App_Data_Model_and_Workflow.md
- knowledge/08_Privacy_and_Approval_Rules.md
- knowledge/09_Service_Catalogue.md
- knowledge/10_WhatsApp_and_AI_Workflows_REDACTED.md
- SETUP_CHECKLIST.md
- references/drive/ (redacted extracts from the relevant Drive documents, plus the Drive source manifest)
- references/Client_Quote_Q-2026-PA01_DRAFT.pdf
- references/PDF_2026-12-15_10-29-16_2369.pdf (image-only Invoice Maker app-listing screenshots)
- references/invoice-maker-screens/*.jpg (same screenshots as images)
- references/repo-sources/* (sanitized StitchCraft repo extracts and brand assets)
- references/drive/* (redacted Drive document extracts; raw private files are not included)

If a file cannot be read, use the inline rules below. Where the attached files and this prompt agree, implement exactly. Where they conflict, use business_settings.example.json and the knowledge files first, then this prompt.

## 1. Correct business information

- Business name: StitchCraft SA.
- Owner/operator: Ian.
- Original base: Bredasdorp, Western Cape, by appointment.
- Current work location can change: the owner is currently in Port Alfred, Eastern Cape. Make "current work location" an editable setting, not a hard-coded value.
- Currency: ZAR. StitchCraft SA is a non-VAT vendor. Do not add VAT, do not calculate VAT, and show "Non-VAT vendor: no VAT charged" on quotes and invoices.
- Quote validity: 14 calendar days, subject to fabric/hardware/leather stock.
- Quote number format: Q-YYYY-NNN. Job number format: SC-XXX. Invoice number format: INV-YYYY-NNN.
- Date format: 12 December 2026. Also store ISO dates internally.
- Measurements: millimetres for curtains/blinds/furniture. Do not use centimetres as the primary unit.
- Brand palette: slate #1E3A4C, ochre #B86B35, cream #F8F6F1, green #1E8449, border #CBD5E1, ink #1E293B, muted #64748B, light #F1F5F9.
- Use the attached StitchCraft logo assets from references/repo-sources/brand/.

Private/correct contact and banking values must NOT be hard-coded in source code or demo data. Add a secure Settings page where Ian enters: trading name, owner name, business address, current work location, WhatsApp number, email, website, EFT bank name, account name, account number, branch code, account type, payment reference prefix, logo, signature and terms. The app must pull all of these into generated PDFs and message drafts. Use placeholders such as [EFT_DETAILS] and [WHATSAPP_NUMBER] until Ian fills Settings.

The attached Client_Quote PDF is a layout example only. Do NOT show "[Client name]", "(draft)", "Draft for Ian's review", or the draft footer note in final generated documents. Use the real client, quote number, dates, line items, terms, EFT details and logo from the app records/settings.

## 2. Product goal and platform

Build an installable, responsive PWA that works offline on Android and desktop. Prefer React/TypeScript with local-first storage (IndexedDB or localStorage), client-side PDF generation, and CSV/JSON import/export. No backend is required for v1. If the platform supports optional cloud sync, include a disabled-by-default Supabase sync adapter, but the app must be fully usable without it.

Design for one owner-operator: large tap targets, card-based mobile views, fast search, minimal clicks, and a clear "next action" on every job. Include a PIN/biometric-style app lock screen if the platform supports it; otherwise include a simple local passcode gate. Do not build a public client portal, e-commerce checkout, or marketing website.

## 3. Functional baseline from the Invoice Maker Android app

Use the Invoice Maker app-listing PDF/screenshots as the FUNCTIONAL baseline, not as a visual design to copy. Reproduce and improve these capabilities:
- One-stop estimate maker, invoice generator, receipt/document manager and invoice manager.
- Create professional quotes/estimates and invoices in minutes.
- Save frequently used clients and line items for reuse.
- Built-in client manager and item/service manager.
- Convert an accepted estimate/quote into an invoice with one tap, preserving client, line items, totals, deposit and balance.
- Clear quote/invoice status and payment status at a glance.
- Change invoice status and payment status manually.
- Custom company logo, website and terms on documents.
- Support taxes, discounts, conditions/terms, attachments and notes. For StitchCraft v1, tax is always 0% and the UI must state non-VAT; still keep discount and surcharge fields for future flexibility.
- Multiple currencies, number formats and date formats as settings; default to ZAR and South African formatting.
- Add a signature to documents.
- Real-time preview while creating a quote or invoice.
- Export estimates and invoices to PDF or images, and print.
- Generate email/WhatsApp message drafts with the PDF attached or linked; never auto-send.
- Offline use and local data ownership.

## 4. Required modules

### 4.1 Dashboard
Show today/this week: new enquiries, quotes awaiting approval, deposits outstanding, jobs in production, completion balances due, overdue invoices, cash collected, direct job costs, gross profit, gross margin, realised R/hour, quote win rate and unpaid completed jobs. Include a "Deposit gate alerts" panel.

### 4.2 Clients / CRM
Fields: client ID, display name, business/property name, segment (Residential, Hospitality, Property Manager, Other), town/zone, phone, email, POPIA marketing opt-in, referral source, notes, repeat opportunity, created date. Use Job ID + town only in any AI/export prompt view; provide a "Copy anonymised job context" button.

### 4.3 Jobs / pipeline
Fields from the StitchCraft CRM tracker: Job ID, enquiry date, client, property/business, segment, town/travel zone, POPIA opt-in, referral source, service category, project requirements, measurements/photo links, fabric/spec, quote number, quote total, materials outlay, required deposit, deposit paid, stage, due date, balance due, final paid, review asked, 6-month repeat note. Status pipeline: 1-New Enquiry, 2-Quoted, 3-Deposit Paid / In Production, 4-Completed & Paid. Add Cancelled and On Hold.

### 4.4 Service & price catalogue
Editable catalogue with the 11 StitchCraft service lines, guide labour prices, bench-time targets, hourly rate and technical standard. Add leather/fixed-seat and conditional/tiered quote support as line-item templates. Every price must be editable; never invent supplier fabric/leather prices.

### 4.5 Quotes / estimates
- Support simple single-total quotes and tiered/conditional quotes (for example: assessment fee, recover-only, recover + padding, structural repairs by separate variation).
- Quote header: business logo/name, "PROVISIONAL QUOTATION" or "QUOTATION", quote ref, date, validity, prepared for, project, currency/tax.
- Optional cream "Important condition" callout for unknown-condition jobs.
- Numbered sections, itemised tables, assumptions/exclusions, standard terms, acceptance/signature block.
- Real-time calculated totals, deposit and balance.
- Real-time A4 PDF preview using the attached Client_Quote layout.
- Versioning: Draft, Ready for Review, Sent, Approved, Declined, Expired, Converted to Invoice.
- "Approve quote" requires a manual confirmation and creates an invoice/job without losing the quote snapshot.
- "Convert to invoice" with one tap, preserving option selected, line items, deposit already paid and balance.

### 4.6 Invoices
Invoice Maker-style invoice generator with: invoice number, issue date, due date, client, job/quote reference, line items, subtotal, discount, travel, deposit already paid, balance due, payment status, EFT details from Settings, notes/terms, signature and PDF export. Statuses: Draft, Sent, Partially Paid, Paid, Overdue, Cancelled. Allow receipt generation for paid invoices.

### 4.7 Payments and deposit gate
- Record deposits and final payments with date, amount, method (EFT/Cash/Instant EFT), reference and note.
- Required deposit formula: 100% of sourced materials + courier + consumables + travel + 50% of labour.
- Balance formula: remaining 50% of labour.
- Block "In Production" until Deposit Paid >= Required Deposit. Show a clear warning and do not silently override.
- Custom-cut materials are non-refundable once cut; add a checkbox and audit entry when materials are marked ordered/cut.
- Never let the AI/app mark a payment as cleared without Ian's manual confirmation.

### 4.8 Job cards / production
Generate a 1-page workshop cutting/coastal QC checklist from an approved quote: quote/job reference, verified steel-tape measurements, number of drops, exact cut length, grain/pile check, lining spec, coastal hardware check, mitred/weighted corners, steam press, photo before packing, sign-off checkboxes.

### 4.9 Documents & attachments
Attach photos, supplier quotes, swatch images, POP notes (metadata only, never bank proof images in AI prompts), signed quotes, invoices and before/after photos. Store files locally/exportably. Generate PDF, PNG preview and printable HTML.

### 4.10 Travel zones
Editable travel zones: Bredasdorp R0 on orders >= R800 or R80 on smaller jobs; shared Thursday coastal route R0–R95; Napier ~32 km RT R160; Arniston ~48 km RT R240; Struisbaai ~60 km RT R295; L'Agulhas ~70 km RT R345; custom km at R4.95/km. Support "current work location = Port Alfred" with R0 local travel, and allow a different base location later. Travel is always a separate quote line.

### 4.11 Settings
All business/private details, rates, margins, consumables tiers, travel rate, quote validity, numbering, terms, document palette, logo, signature, data export/import, backup/restore, POPIA preferences and app lock.

### 4.12 KPI & reports
Weekly KPI dashboard based on the 13-week StitchCraft template: enquiries, quotes sent, quotes won, win rate, service cash, kit units/cash, total cash in, direct job costs, billable hours, gross profit, GP %, realised R/hr, fixed overhead, net operating cash, unpaid completed, admin hours. Add export to CSV.

### 4.13 Audit log
Append-only local log for quote created/approved/sent, deposit recorded, status changed, payment confirmed, invoice generated, PDF exported, settings changed and data imported/exported. Include timestamp and actor "Ian".

## 5. Exact quote/pricing logic

Use these formulas. Show step-by-step calculation in an expandable "Calculation audit" panel.

For curtain jobs:
- drops = max(1, ceil(track_width_mm * fullness / usable_roll_width_mm))
- cut_length_mm = finished_drop_mm + hem_heading_allowance_mm + pattern_repeat_mm
- face_metres = ceil((drops * cut_length_mm / 1000) * 1.03 * 10) / 10
- lining_metres = ceil((drops * (finished_drop_mm + 220) / 1000) * 10) / 10
- raw_materials = face_metres * face_cost_per_m + lining_metres * lining_cost_per_m + hardware_cost
- client_materials_line = raw_materials * 1.15
- logistics_line = inbound_courier + consumables + travel
- labour_line = hours * hourly_rate
- quote_total = client_materials_line + logistics_line + labour_line
- required_deposit = client_materials_line + logistics_line + 0.5 * labour_line
- balance_on_completion = 0.5 * labour_line
- gross_profit = quote_total - (raw_materials + logistics_line)
- gross_margin_pct = gross_profit / quote_total
- realised_r_per_hour = gross_profit / max(0.5, hours)

For non-curtain jobs, use the same line-item engine: landed material cost x 1.15, courier/consumables/travel pass-through, labour at the selected rate, then the same deposit/balance rules.

Defaults:
- Minimum workshop job charge R120.
- Labour rates R200/hr standard alterations, R220/hr specialist curtains/cushions, R240/hr Roman blinds/technical/coastal/rush. Website estimator uses blended R220/hr.
- Materials procurement/cutting-risk margin 15%.
- Consumables tiers R35 small / R65 medium / R95 large.
- Courier pass-through.
- SARS travel rate R4.95/km from 1 March 2026.
- Quote valid 14 days.
- Target gross margin >50% custom / >80% CMT; realised gross profit per bench hour must exceed R220/hr.

Never invent fabric, leather, foam or hardware prices. If a supplier price is missing, show a red "Supplier price required" validation and block final approval, but allow a clearly labelled internal estimate/draft.

## 6. Quote and invoice PDF layout

Use references/Client_Quote_Q-2026-PA01_DRAFT.pdf as the exact visual template for both quotes and invoices. Match:
- A4 portrait, 18 mm left/right/top margins, 22 mm bottom margin.
- Header: logo top-left, STITCHCRAFT SA wordmark, short tagline, right-aligned "PROVISIONAL QUOTATION" / "QUOTATION" / "INVOICE", reference and date. Ochre rule under header.
- Compact metadata rows: Prepared for, Project, Validity, Currency/tax.
- Cream callout with ochre left border for important conditions.
- Numbered sections with slate headings.
- Tables: slate #1E3A4C header, white bold text, ochre bottom rule, zebra rows white/#F1F5F9, right-aligned currency, thin #CBD5E1 borders.
- Green-tinted deposit rows.
- Footer on every page: "StitchCraft SA | Provisional quotation | Q-YYYY-NNN | 12 December 2026" and page number.
- Sections: 1 Quotation options, 2 What is included, 3 Deposit and balance, 4 Assumptions/exclusions/logistics, 5 Standard terms, 6 Acceptance/signature.
- For invoices, keep the same visual language but rename sections appropriately: 1 Invoice summary, 2 Line items, 3 Payments received, 4 Balance due, 5 Terms/EFT, 6 Notes/acknowledgement.
- Use Helvetica/Arial-equivalent typography; body 8.5 pt, headings 13 pt/9.5 pt, table 7.8–8.5 pt.
- Support automatic multi-page tables with repeated header rows.
- Include EFT details from Settings on final approved quotes and all invoices. Include a WhatsApp/email draft button, not auto-send.
- Remove all draft/placeholder text from final PDFs.

## 7. Data model

Implement these entities with relations:
- BusinessSettings (singleton)
- Client
- Job
- ServiceItem
- MaterialPrice
- TravelZone
- Quote
- QuoteOption (for tiered quotes)
- QuoteLineItem
- Invoice
- InvoiceLineItem
- Payment
- Expense
- DocumentAttachment
- ConsentRecord
- AuditLog
- KpiWeek

Every quote/invoice line item needs: description, basis/spec, quantity, unit, unit cost/rate, markup %, line total, cost category (materials, courier, consumables, travel, labour, fee, discount), deposit-eligible boolean, labour-half-eligible boolean, supplier/source, notes.

Store both the calculated snapshot and the inputs so historical PDFs can be reproduced exactly even if settings change later.

## 8. Approval, privacy and safety rules

- Human-in-the-loop: the app may draft quotes, messages, job cards and posts, but may not send WhatsApp/email, place supplier orders, commit expenditure, mark payments cleared, or overwrite financial records without Ian's explicit manual action.
- No invented supplier prices.
- No real bank account, phone number, email address, client surname/address, ID number, gate code or proof-of-payment image in any AI prompt, demo record, log or exported sample. Use placeholders until Settings are filled.
- POPIA: store consent opt-in/out with timestamp and source; support "Reply STOP to opt out" in promotional message drafts; provide anonymised job context export using Job ID + town only.
- Default all data to local/private. Do not enable public sharing or cloud sync by default.
- Include a visible "Review before sending" checklist on every generated client message.
- Include a "Data minimisation" toggle that hides phone/email/address fields in list views.

## 9. Workflows to implement

1. New enquiry -> capture town, photos, rough measurements -> create Job SC-XXX -> status 1-New Enquiry.
2. Measure/photo review -> choose service template -> enter supplier prices -> calculate quote -> status 2-Quoted -> generate PDF using Client_Quote layout -> Ian reviews and sends manually.
3. Client approves -> record approval -> convert quote to invoice -> request deposit -> block production until deposit gate passes.
4. Deposit paid -> status 3-In Production -> generate workshop job card -> attach before/after photos.
5. Completion -> record final payment -> status 4-Completed & Paid -> generate receipt -> ask for review -> schedule 6-month repeat note.
6. Friday KPI check -> enter weekly numbers -> dashboard shows GP/hr, cash bottleneck and one Monday action.

## 10. Demo data

Seed the app with clearly fictional, non-sensitive sample records only: "Example Homeowner", "Example Guesthouse", no real phone numbers, no real emails, no bank details, no street addresses. Include one Port Alfred fixed-seat example with tiered options and R0 travel to demonstrate conditional quoting, but label it "Example only".

## 11. Acceptance criteria

The app is done when:
1. It runs offline as an installable PWA on Android and desktop.
2. Ian can create a client, job, tiered quote, invoice, payment and job card without leaving the app.
3. Quote totals, deposit and balance match the formulas above and show a calculation audit.
4. Deposit gate blocks production until the required deposit is recorded.
5. A quote converts to an invoice with one tap and preserves the snapshot.
6. Generated quote/invoice PDFs match the attached Client_Quote layout and use real Settings data, not placeholders.
7. Invoice Maker-style client/item managers, status tracking, real-time preview, PDF/image export, print and message drafts all work.
8. No message, email, WhatsApp, supplier order or payment is sent/committed automatically.
9. No real bank/contact/client details appear in code, demo data, logs or AI prompt exports.
10. CSV/JSON backup, restore, KPI export and audit log work.
11. The UI uses StitchCraft colours/logo and a plain, practical craftsman tone, not luxury-marketing language.
12. All currency is ZAR, non-VAT, with 14-day quote validity and R4.95/km travel defaults.

Build the full app now. Ask no clarifying questions; use the attached knowledge files and the defaults above. Return the runnable app, source code, and a short setup checklist.

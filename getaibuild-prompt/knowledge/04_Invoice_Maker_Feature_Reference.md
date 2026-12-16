# Invoice Maker Android app — feature reference

Transcribed from the user-attached image-only PDF `PDF_2026-12-15_10-29-16_2369.pdf` and the six screenshot JPGs in `references/invoice-maker-screens/`. This is a functional benchmark, not a visual design to copy. Third-party developer contact email and device-specific details are intentionally omitted.

## App identity

- Display name: Invoice Maker.
- Store listing title: My Invoice Maker & Invoice Details.
- Installed app version shown in Android App info: 1.02.49.1125.
- Store listing version shown: 1.02.76.1123.
- APK/package name: `invoice.invoicemaker.estimatemaker.billingapp`.
- Required OS: Android 6.0 and up.
- App size: 39 MB.
- Offered by: Gulooloo Tech Co., Ltd.
- Installed via Universal Manager on the user's device.

## Positioning

"Simple and Easy Invoice Maker, Estimate Maker" for self-employed people and small business owners. A dedicated billing app to make invoices and estimates professionally, anytime and anywhere, and manage business billing documents in one place.

## Key features to reproduce

- One-stop estimate maker, invoice generator and invoice manager.
- Easy invoice maker: create invoices and generate estimates in minutes.
- Create an invoice and send it to a customer anytime, anywhere.
- Make estimates, send them to contractors/clients, and convert estimates into invoices easily.
- Manage invoices and estimates for each business clearly.
- Well-designed invoice and estimate templates.
- Customise estimates and invoices with company logo, website and terms.
- Built-in client manager and item manager.
- Save frequently used clients and items for reuse.
- Support customising clients, taxes, discounts, conditions/terms and attachments.
- Support multiple currencies, number formats and date formats.
- Support adding an invoice signature.
- Real-time preview during invoice and estimate creation.
- Clear invoice and estimate status for payment tracking.
- Change invoice status and payment status easily.
- Export estimates and invoices to PDF or images, or print directly.
- Send estimates and invoices to others via email/message draft.
- Convert a generated estimate to an invoice with one tap.
- Create instant invoices "to go" and calculate complex figures on the phone.
- Simple invoice manager with overview of all payment statuses at a glance.
- Receipt maker / bill generator mentioned in the listing.

## StitchCraft-specific adaptations

- Tax is 0% and documents must state "Non-VAT vendor: no VAT charged".
- Default currency ZAR and South African date/number formats.
- Deposits are not generic part-payments: they follow the StitchCraft deposit gate (100% materials/courier/consumables/travel + 50% labour).
- Quote-to-invoice conversion must preserve tiered option selection, required deposit, deposit already paid and balance.
- Message sending is draft-only; Ian reviews and sends manually.
- Client data is private and POPIA-aware; no public client portal in v1.

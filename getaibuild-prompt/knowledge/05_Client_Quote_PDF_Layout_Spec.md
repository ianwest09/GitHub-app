# Client Quote PDF layout specification

Source: user-attached `Client_Quote_Q-2026-PA01_DRAFT.pdf` and `port-alfred-two-seater-quote/build_quote_pdf.py`. Use this layout for generated quotes and invoices, with correct live data instead of placeholders.

## Page setup

- A4 portrait.
- Margins: 18 mm left/right/top, 22 mm bottom.
- Content width: A4 width - 36 mm.
- Footer line at 16 mm from bottom, footer text at 11 mm.
- Two-page document in the example; support automatic pagination with repeated table headers.

## Colours

| Role | Hex |
|---|---|
| Slate / primary | `#1E3A4C` |
| Ochre / accent | `#B86B35` |
| Cream / callout | `#F8F6F1` |
| Green / deposit | `#1E8449` |
| Green tint / deposit row | `#E8F5E9` |
| Border | `#CBD5E1` |
| Ink | `#1E293B` |
| Muted | `#64748B` |
| Light zebra | `#F1F5F9` |

## Typography

- Font family: Helvetica or Arial-equivalent.
- Brand: 15 pt bold, slate.
- Brand subtitle: 7.5 pt, muted.
- Right metadata: 8.5 pt bold, slate.
- H1 section: 13 pt bold, slate.
- H2 subsection: 9.5 pt bold, slate.
- Body: 8.5 pt, 11.5 pt leading, ink.
- Table header: 7.8 pt bold, white.
- Table body: 7.8–8.5 pt.
- Tiny notes: 7 pt, muted.
- Currency right-aligned.

## Header

Three-column table:
1. 20 mm: StitchCraft logo.
2. 102 mm: `STITCHCRAFT SA` + short tagline.
3. 52 mm: right-aligned document title, reference and date.

Example titles: `PROVISIONAL QUOTATION`, `QUOTATION`, `INVOICE`, `RECEIPT`.

Below header: 1.6 pt ochre rule.

## Metadata block

Four compact rows:
- Prepared for / Bill to
- Project / Job description
- Validity / Due date
- Currency / tax: `ZAR. Non-VAT vendor: no VAT charged.`

Use label column 34 mm, no heavy borders, thin rules between rows.

## Important-condition callout

Cream background, 3 pt ochre left border, 0.4 pt border box, 8–10 mm padding. Use for unknown stuffing/frame, provisional pricing, stock or inspection conditions. Omit when not needed.

## Section order for quotes

1. `1. Quotation options`
2. `2. What is included in Option [x]`
3. `Option [x] additions` (if tiered)
4. `3. Deposit and balance`
5. `4. Assumptions, exclusions and logistics`
6. `5. Standard terms`
7. `6. Acceptance`

## Table style

- Header background slate, white bold text, 0.8 pt ochre bottom rule.
- Body rows alternate white and `#F1F5F9`.
- Thin `#CBD5E1` grid and bottom rules.
- 6 mm horizontal padding, 5 mm vertical padding.
- Top-aligned cells.
- Amount column right-aligned.
- Total rows use cream background and 0.8 pt ochre top rule.
- Deposit rows use `#E8F5E9` background.
- Repeat header row on page breaks.
- Keep subsection heading with its table using a keep-together rule.

## Quote options table

Columns: `Option` (15 mm), `Scope` (119 mm), `Provisional total` (40 mm). Highlight the recommended recover-only tier lightly green. Option 4 / structural work says "By separate written variation after strip-out. Not included above."

## Deposit table

Columns: blank/description (94 mm), `Option 2` (40 mm), `Option 3` (40 mm). Rows: Provisional total; Deposit to book/order; Balance on completion. Deposit row green tinted. Include footnote: custom-cut leather/fabric is non-refundable once cut; EFT details on final approved quote.

## Bullets and terms

Use small `•` bullets with 9 mm left indent and -8 mm first-line indent. Number terms 1–7 in the same compact style.

## Acceptance block

Three columns: Client name, Signature, Date. Underlines `______________________________`. Short instruction above. No draft note in final documents.

## Footer

Left: `StitchCraft SA | Provisional quotation | Q-YYYY-NNN | 12 December 2026`
Right: `Page N`

## Correct-information rules

The attached example PDF is a draft. Generated final documents must:
- Replace `[Client name]` with the real client display name.
- Replace `Q-2026-PA01 (draft)` with the live quote/invoice number and remove `(draft)`.
- Use the live business trading name, logo, current work location and contact/EFT settings.
- Include EFT details on the final approved quote and all invoices.
- Remove `Draft for Ian's review...` and all placeholder/bracketed notes.
- Use real line items, terms, dates, totals, deposit and balance from the saved snapshot.
- Keep the R0 travel line when no travel applies, rather than deleting the row.

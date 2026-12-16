# Privacy, POPIA and human-approval rules

Safe extract from the StitchCraft AI SOP, phone setup PDF and master strategy. No real client or bank data included.

## Human-in-the-loop permissions

The app/AI MAY:
- Research, summarise voice notes and structure job cards.
- Calculate draft quantities and Rand totals for checking.
- Draft polite quotes, WhatsApp/email messages, job cards, Facebook posts and KPI diagnostics.
- Format documents and exports.

The app/AI MAY NOT:
- Commit StitchCraft SA to supplier orders or expenditure.
- Send WhatsApp/email messages or publish posts without Ian's manual review and tap.
- Invent fabric, leather, foam, hardware or courier prices.
- Mark a payment as cleared without Ian's manual confirmation.
- Overwrite financial/deposit records or client records directly without an explicit save action and audit entry.
- Connect an autonomous chatbot to the client WhatsApp number.

Ian retains 100% final authority over measurements, pricing, promises and terms.

## POPIA data minimisation

- Never paste a client's surname, residential street address, ID number, gate/alarm code, email, phone number or bank proof-of-payment into a public AI chat or prompt export.
- Use Job ID + town only: `Job SC-014, Arniston`.
- Turn off "Improve the model for everyone / chat history training" in external AI tools.
- Lock the device with biometric/PIN and 2-step verification.
- Store consent for electronic direct marketing. POPIA protects both natural and juristic persons.
- Only send promotional broadcasts to contacts with recorded positive opt-in or existing paying customers for similar services.
- Include "Reply STOP to opt out" on promotional drafts.
- Never add clients to public WhatsApp groups.
- Do not set Drive/Sheets links to "Anyone with link".

## App implementation requirements

- Add `popia_opt_in`, `opt_in_source` and `opt_in_timestamp` to Client.
- Add a "Copy anonymised job context" button that outputs only `Job SC-XXX, Town, service category`.
- Add a Data Minimisation toggle that hides phone/email/address in list views and exports.
- Mark attachments containing private data and exclude them from AI context exports.
- Default all storage to local/private; cloud sync off by default.
- Include an app lock / passcode gate.
- Log settings changes and data exports.
- Use placeholders `[EFT_DETAILS]`, `[WHATSAPP_NUMBER]`, `[EMAIL]` until Settings are filled.
- Never seed demo data with real phone numbers, emails, addresses, bank details or client surnames.

## Review-before-send checklist

Every generated client message must show:
- [ ] Client name and job reference correct
- [ ] Measurements checked against steel-tape/site notes
- [ ] Supplier prices verified, not invented
- [ ] Rand totals and deposit recalculated
- [ ] Terms and EFT details from Settings
- [ ] Tone sounds like Ian, not a corporate bot
- [ ] No private data in AI prompt/export
- [ ] Ian manually taps Send

## Shopfloor SOP

1. Capture fast: voice-note measurements and requests immediately.
2. Strip personal data before AI.
3. Double-check drops and Rand maths.
4. Read every AI-drafted message aloud before sending.
5. Lock records weekly on Friday at 16:30 and back up photos.

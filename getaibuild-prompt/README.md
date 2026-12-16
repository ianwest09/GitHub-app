# StitchCraft SA getaibuild.com prompt pack

This folder contains a copy-paste prompt and a safe reference bundle for building a StitchCraft SA operations app in https://getaibuild.com/.

## What to do

1. Open https://getaibuild.com/.
2. Upload `StitchCraftSA_getaibuild_bundle.zip` if the builder accepts a zip. If it only accepts individual files, upload every file under `knowledge/`, every file under `references/`, and `business_settings.example.json`.
3. Copy the entire contents of `PROMPT.md` into the prompt box and run it.
4. When the app is generated, open its Settings page and fill the private fields: trading name, WhatsApp, email, EFT bank/account/branch, address, logo, signature and current work location. A private settings file with the real EFT values is at `../private-business-records/getaibuild_settings_private.json`; paste those values into Settings, do not upload the file to public AI.
5. Review the generated quote/invoice PDF before sending anything. Replace any placeholder settings and remove any demo data before real use.

## Main files

- `PROMPT.md` — the complete copy-paste build prompt.
- `COPY_PASTE_PROMPT.txt` — plain-text alias of `PROMPT.md` for easy copying.
- `SETUP_CHECKLIST.md` — what to check after getaibuild.com generates the app.
- `BUNDLE_MANIFEST.txt` — file list, sizes and short hashes.
- `business_settings.example.json` — safe settings template with placeholders for private data.
- `StitchCraftSA_getaibuild_bundle.zip` — all prompt, knowledge, reference and brand files in one upload.
- `knowledge/` — redacted StitchCraft rules, rate card, quote formulas, Invoice Maker feature reference, PDF layout spec, Drive manifest, data model, privacy rules, service catalogue and workflow templates.
- `references/` — attached PDFs, Invoice Maker screenshots, redacted Drive extracts, sanitized repo extracts and brand assets.
- `references/drive/` — safe redacted extracts from the relevant Drive documents, plus the Drive source manifest.

## Privacy decisions

The original private Drive files contain real bank details, phone numbers and client-facing scripts. Those raw values are deliberately NOT copied into this public prompt pack or into any markdown knowledge file. The generated app must keep them in a private Settings record and use placeholders until Ian fills them in.

The bundle does include the two user-attached PDFs because they were supplied for this build: the Client Quote layout example and the image-only Invoice Maker app-listing PDF. It also includes safe StitchCraft repo extracts and brand assets. It does not include raw copies of the private Drive PDFs, workbooks, scripts or bank-detail files.

## Drive source

Original private folder: https://drive.google.com/drive/folders/1DsE89zC5wcQP6BXJyW5UAcW2nd11VzMG

See `knowledge/06_Drive_Source_Manifest.md` for the 15 files found in that folder and which ones informed this pack.

## Not done

- No app has been deployed.
- No client message has been sent.
- No private bank/contact detail has been written into the prompt or knowledge files.
- Nothing in this folder has been pushed to GitHub.

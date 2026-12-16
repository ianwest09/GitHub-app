# Connected Google Drive source manifest

Private folder: **StitchCraft SA - PRIVATE Paid Kit, Owner & Bank Files**
https://drive.google.com/drive/folders/1DsE89zC5wcQP6BXJyW5UAcW2nd11VzMG

Found 15 files on 15 December 2026. Links require the connected Google account. Original files may contain real bank details, phone numbers and client-facing scripts; the safe extracts in this prompt pack do not copy those values.

## Files used directly for safe knowledge extracts

| File | Link | Used for |
|---|---|---|
| StitchCraft_SA_Day1_Commercial_Toolkit.pdf | https://drive.google.com/file/d/1R8W_VIdpSI53c29ktcVb74mmz3ijoBm1/view | Rate card, travel zones, quotation terms, CMT clause, POPIA consent. Redacted into `02_Rate_Card_and_Standard_Terms_REDACTED.md`. |
| StitchCraft_SA_Master_Operations_System.xlsx | https://docs.google.com/spreadsheets/d/1gelPeGTTPotbR57BLUVvoHhd2iJWX7w5/edit | CRM fields, quote calculator, printable quote, workshop job card, KPI dashboard. Summarised in `03_Quote_Calculator_Logic.md` and `07_App_Data_Model_and_Workflow.md`. |
| StitchCraft_SA_Offline_Phone_Quoter.html | https://drive.google.com/file/d/1JMQBicUYpKyZz_UYH7lYZ9cKQjrUPHEN/view | Offline calculator logic, colour palette, WhatsApp scripts and AI prompts. Redacted into `03`, `05`, `10`. |
| StitchCraft_SA_Phone_Setup_and_AI_Prompts.pdf | https://drive.google.com/file/d/1hpj7oT8P1R1g5BtbkDwXU-Kfnwf9r_kN/view | WhatsApp Business profile, catalogue cards, quick replies, POPIA/human-in-loop rules, mobile AI prompts. Redacted into `09`, `10`, `08`. |
| WhatsApp_Business_and_Paystack_Setup_Copy.md | https://drive.google.com/file/d/1F3K-vwEWcsDIGVRoWBYrQZP9ysHX6swH/view | Business profile, catalogue copy, quick replies, Paystack kit copy. Redacted into `09`, `10`. |
| The_Guesthouse_Textile_Management_Kit_SA_Edition.pdf | https://drive.google.com/file/d/187BPArqxQX8HLKA08cP-_IAfiW3cY0Iy/view | Hospitality service language, measuring rules, coastal specs, inspection forms, quote comparison logic. Summarised in `01`, `09`. |
| Guesthouse_Textile_Management_Workbook_ZAR.xlsx | https://docs.google.com/spreadsheets/d/1Dypvg3MZRmIMdT8MpFDCkWl2T6BLzs99/edit | Companion workbook: room register, repair-vs-replace scorer, fullness comparator, annual budget. Informs KPI/report module. |
| Guesthouse_Textile_Management_Kit_Paystack_Bundle.zip | https://drive.google.com/file/d/1z5Q_BuxLsdDcj4AsyDsfFFNHODF1TSuV/view | Digital product bundle context; informs document/product module only. Not copied into repo. |
| StitchCraft_SA_Complete_Phone_Pack.zip | https://drive.google.com/file/d/1L1FiJQlmiys1rh74SghfC3mkuE-_DRt0/view | Source pack containing phone assets; referenced for completeness, not unpacked. |
| StitchCraft_Logo_Transparent.png | https://drive.google.com/file/d/1keLuhf4wsm60XoXsBNBrqagWCztYX_9D/view | Brand asset reference. Equivalent safe repo logo included in bundle. |
| StitchCraft_Profile_Picture_1080.png | https://drive.google.com/file/d/1bHQY5soComG0PWGxLrGreWzHsXRQC0mM/view | Brand asset reference. Equivalent safe repo profile image included in bundle. |

## Files listed but not used as app source

| File | Link | Reason |
|---|---|---|
| build_kit_pdfs.py | https://drive.google.com/file/d/1dfBXL4Z5Gy12NP1dpaarzxRVwtCaW89y/view | Build script for PDF kit; not an operations rule source. |
| build_phone_pack.py | https://drive.google.com/file/d/1_0ojkIhPG1V4RqDWIbqifMgGeq1CJPn1/view | Build script for phone pack; not an operations rule source. |
| build_workbooks.py | https://drive.google.com/file/d/1jaOx9WdMZRWQHgkO0N7KlryoPrZeYC3S/view | Build script for workbooks; not an operations rule source. |
| purge_private_history.sh | https://drive.google.com/file/d/1HtxA7DJBHJq8TITq8Goxuay-UKCp8lxG/view | Private maintenance script; deliberately excluded from prompt and bundle. |

## Handling rule

Do not upload the raw private Drive files into a public AI builder if they contain bank details, phone numbers, client details or proof-of-payment references. Use the redacted knowledge files and enter the real values only in the generated app's private Settings page.

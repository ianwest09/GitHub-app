# Quote calculator, CRM and KPI logic

Safe extract from `StitchCraft_SA_Master_Operations_System.xlsx`, `02_Quote_and_Margin_Calculator.csv`, `01_Customer_CRM_and_Job_Tracker.csv` and `05_AI_Operating_Procedure_and_Prompts.md`. No real client phone numbers, emails or bank details included.

## Core formula

`Client materials line = (landed material cost) x 1.15`

`Logistics line = inbound courier + consumables + travel`

`Labour line = estimated hours x selected hourly rate`

`Total client quote = client materials line + logistics line + labour line`

`Required deposit = client materials line + logistics line + 50% of labour line`

`Balance on completion = remaining 50% of labour line`

`Gross profit = quote total - (raw material base cost + logistics line)`

`Gross margin % = gross profit / quote total`

`Realised R/hour = gross profit / billable hours`

Targets: >50% gross margin on custom work, >80% on CMT, and realised gross profit per bench hour > R220/hr.

## Curtain-specific calculations

Inputs:
- Track/pole width mm
- Finished drop mm
- Fullness multiplier (2.0 tape/wave, 2.1 B&B, 2.2–2.5 pinch pleat, 1.05 Roman)
- Usable fabric roll width mm (default 1370 mm for a 140 cm roll)
- Hem + heading allowance mm (default 300 mm)
- Vertical pattern repeat mm
- Face fabric cost per metre
- 3-pass lining cost per metre
- Hardware/track/zip cost
- Inbound courier
- Consumables tier
- Workshop + installation hours
- Hourly rate
- Return travel km
- Shared route fee

Calculations:
- `drops = max(1, ceil(track_width_mm * fullness / usable_roll_width_mm))`
- `cut_length_mm = finished_drop_mm + 300 + pattern_repeat_mm`
- `face_metres = ceil((drops * cut_length_mm / 1000) * 1.03 * 10) / 10`
- `lining_metres = ceil((drops * (finished_drop_mm + 220) / 1000) * 10) / 10`
- `raw_materials = face_metres * face_cost + lining_metres * lining_cost + hardware`
- `client_materials = raw_materials * 1.15`
- `logistics = courier + consumables + (return_km * 4.95) + shared_route_fee`
- `labour = hours * rate`

Always round whole fabric drops UP. Add 3% cutting/squaring safety to face fabric. Use a steel tape and site-verified dimensions before cutting.

## Line-item categories

Use these categories so the deposit engine works for any job, not only curtains:
- `materials` — eligible for 15% margin and 100% deposit
- `courier` — pass-through, 100% deposit
- `consumables` — pass-through, 100% deposit
- `travel` — pass-through, 100% deposit
- `labour` — 50% deposit, 50% balance
- `assessment_fee` — configurable; if credited against an accepted quote, store as a credit line
- `discount` — negative line, must be approved
- `contingency` — separate written variation only

## CRM / job tracker fields

Job ID, Enquiry Date, Client Name, Property/Business, Segment, Town/Travel Zone, POPIA Opt-In, Referral Source, Service Category, Quote #, Quote Total, Materials Outlay, Required Deposit, Deposit Paid, Stage (1–4), Due Date, Balance Due, Final Paid, Review Asked, 6-Month Repeat Note.

Rule: **NEVER order fabric or cut cloth until Deposit Paid >= Required Deposit.**

Stages:
1. New Enquiry
2. Quoted
3. Deposit Paid / In Production
4. Completed & Paid

## Workshop job card checkpoints

- Quote / job reference and fabric roll label
- Verified steel-tape track width
- Verified finished drop
- Number of drops to cut
- Exact cut length per face drop
- Lining total metres and spec
- Coastal hardware / heading check (nylon hooks, UV thread)
- Mitred weighted corners, double 100 mm hem, steam press
- Hang-test and photo before packing
- Bench sign-off

## Weekly KPI fields

Week, Week Ending, Phase, Enquiries, Quotes Sent, Quotes Won, Win Rate %, Service Cash, Kit Units, Kit Cash, Total Cash In, Direct Job Costs, Billable Hours, Gross Profit, GP %, Realised R/Hr, Fixed Overhead, Net Operating Cash, Unpaid Completed, Admin Hours.

## Conditional / tiered quote example

For old fixed seats or unknown padding, do not quote one fixed price. Use:
1. Paid condition assessment, credited back if accepted.
2. Recover-only tier if padding/frame are sound.
3. Recover + padding replacement tier.
4. Springs/webbing/frame repairs by separate written variation after strip-out.

This protects the owner from hidden-condition risk and matches the strategy's exclusion of heavy sprung frame re-upholstery.


---

# Workbook sheet map (safe extract)

Source: `StitchCraft_SA_Master_Operations_System.xlsx`
https://docs.google.com/spreadsheets/d/1gelPeGTTPotbR57BLUVvoHhd2iJWX7w5/edit

1. `1_CRM_Job_Tracker` — 12-stage customer CRM, deposit gate and retention tracker. Rule: never order fabric or cut cloth until Deposit Paid >= Required Deposit.
2. `2_Curtain_&_Quote_Calc` — client/window dimensions, fullness, roll width, hem/heading, pattern repeat, material costs, courier, consumables, hours, rate, travel, outputs for materials/logistics/labour/total/deposit/balance/gross profit.
3. `3_Printable_Client_Quote` — quotation & specification summary with prepared-for, quote ref, project/room, validity, description, qty/spec, unit basis, line total, total, deposit, balance, terms.
4. `4_Workshop_Job_Card` — cutting and coastal QC sign-off checkpoints.
5. `5_Weekly_KPI_Dashboard` — 13-week performance and cash-flow dashboard.

All EFT/contact values in the original workbook are intentionally replaced by `[EFT_DETAILS]` / `[WHATSAPP_NUMBER]` placeholders in this extract.

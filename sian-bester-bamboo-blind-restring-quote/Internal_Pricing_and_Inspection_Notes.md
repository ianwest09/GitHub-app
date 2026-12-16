# Internal pricing & inspection notes — Sian Bester bamboo roller blind restring

**Not for the client.** Drafted 12 December 2026. Quote ref Q-2026-PA02. Job ID SC-003.

Client contact details are deliberately kept in the gitignored `private-client-records/Sian_Bester_Q-2026-PA02.md`, not in this public quote pack. Use `Job SC-003, Port Alfred` in any AI prompt.

## 1. Commercial decision

This is a dropped-off blind restring with a supplied cord-length calculation, not unknown structural upholstery. A single bounded quote is appropriate, but it must still carry a condition assumption and a written-variation clause because the slats, headrail, roller, cord lock and guide holes cannot be confirmed sound from the cord measurements alone.

Do **not** add a Bredasdorp travel/call-out charge: the client is in Port Alfred, the blind was dropped off, and Ian is currently in Port Alfred. Travel = **R0**.

## 2. Rates and terms used

- `StitchCraft_SA_Day1_Commercial_Toolkit.pdf` — minimum workshop charge R120; 15% margin on sourced materials; R240/hr technical/rush rate; R35/R65/R95 consumables tiers; 100% consumables/courier/travel + 50% labour deposit; 14-day validity; 14-day workmanship snag promise; CMT disclaimer.
- Rate card line 7, **Roman blind re-cording & safety upgrade**: R350–R580 / blind, 1.5–2.2 hr at R240/hr, UV braided cord, guide rings, wall safety cleat. A bamboo roller blind restring is treated as the closest technical re-cording analogue.
- `StitchCraft_SA_Master_Operations_System.xlsx` / `02_Quote_and_Margin_Calculator.csv` — `total = client materials line + logistics + labour`; `deposit = client materials + logistics + 50% labour`; `balance = 50% labour`.
- `getaibuild-prompt/knowledge/02_Rate_Card_and_Standard_Terms_REDACTED.md` and `03_Quote_Calculator_Logic.md` — safe redacted extracts of the above.

## 3. Cord quantity

Client-supplied cord runs:

```text
137 cm + 152 cm + 300 cm + 300 cm = 889 cm = 8.89 m
```

Cut **9 m** from stock. No further allowance is added; verify each run against the blind before cutting. Offcuts stay with the job.

Public supplier anchors (benchmarks only — confirm before any special order):

- Ragland Fabrics lists Roman Blind Cord rolls from R78 and 2 mm nylon cord at about R2/m; a 150 m Roman Blind Cord roll is listed at R156, i.e. about R1.04/m [1](https://raglandfabrics.co.za/collections/cords) [1](https://raglandfabrics.co.za/products/roman-blind-cord).
- Mini Matters lists 2 mm nylon cord at R3.50–R4.00/m [7](https://minimatters.co.za/shop/2mm-nylon-cord-assorted-colours/).
- Because only 8.89 m is needed, ordering a full roll plus a R195 courier fee would be poor value. The quote therefore uses the standard **R65 medium consumables tier** and assumes cord is cut from workshop stock or bought locally. If a special colour/thickness must be ordered, reprice with the actual supplier price + courier + 15% procurement/cutting-risk margin.

## 4. Market sanity check

Public 2026 South African blind-repair benchmarks:

- Cape Window Blinds charges a R644–R874 call-out and separately itemises restringing/re-cording of bamboo blinds [1](https://www.capewindowblinds.co.za/blinds-repairs-service.html).
- A Table View guide lists complete restringing at R300–R400 [2](https://topcd.co.za/blinds-in-table-view/).
- A Johannesburg guide lists minor re-stringing from R150 and complete re-stringing at R300, with call-outs commonly R350–R600 [4](https://blindsdesigns.co.za/blind-repair-prices/).
- A Cape Town guide lists common restring fixes at R150–R600 plus parts, with assessment/call-out from about R350 [8](https://www.windowblindscptn.co.za/blind-repairs-cape-town/).

StitchCraft's **R485 all-in** sits above the bare R300–R400 complete-restring guides, but it includes no call-out, uses the owner's R240/hr technical rate, includes consumables, and reflects a 1.75 hr midpoint of the 1.5–2.2 hr rate-card target. It remains well below a typical call-out-plus-repair quote.

## 5. Price build

| Line | Calculation | Client line |
|---|---:|---:|
| Cord / findings | R65 medium consumables tier; no courier, no 15% margin because cord is a stock consumable | R65 |
| Technical re-cording labour | 1.75 hr × R240/hr | R420 |
| Travel / call-out | Owner currently in Port Alfred; blind dropped off | R0 |
| **Quote total** | R65 + R420 + R0 | **R485** |

Deposit / balance (calculated from the rounded client-facing lines):

- Deposit = R65 + 50% × R420 = **R275**.
- Balance = 50% × R420 = **R210**.
- Check: R275 + R210 = **R485**.

Internal margin check: gross profit ≈ R420 (R65 consumables treated as pass-through), gross margin ≈ 86.6%, realised gross profit per bench hour ≈ R420 / 1.75 = **R240/hr**. This exceeds the >50% custom-work target and the >R220/hr bench-hour target.

## 6. Travel status and contingency

**Owner correction:** Ian is currently in Port Alfred, so travel/call-out is **R0**. The client also dropped the blind off, so there is no call-out or installation travel. Keep this as a scheduling condition: if the job is delayed until after Ian leaves Port Alfred and the workshop is again Bredasdorp-based, requote travel before accepting the deposit. Do **not** add the Bredasdorp–Port Alfred distance contingency to the client quote.

## 7. Inspection / information checklist

Before cutting or starting:

1. Photograph the blind front, back, headrail, cord lock and existing cord path.
2. Confirm the four measured runs (137 / 152 / 300 / 300 cm) against the actual blind, not just the note.
3. Confirm cord colour and diameter available from stock.
4. Check all bamboo slats for cracks, sun-rot, damp, bowing and missing guide holes.
5. Check headrail, roller, cord lock and any guide rings for wear or seizure.
6. Ask whether a child-safe wall cleat is required; price separately if so.
7. Confirm collection date/time and that no re-installation is expected.
8. If any component beyond the cord is faulty, stop and issue a written variation before extra work.

## 8. Before sending the client PDF

- Confirm quote number Q-2026-PA02 and the 26 December 2026 expiry.
- Confirm the correct trading name/header and add EFT details to the final approved quote; bank details are deliberately not stored in this public repo.
- Confirm the cord colour/thickness is actually available from stock; if not, reprice with supplier cost + courier + 15% margin.
- Confirm the no-travel condition still applies on the scheduled job date.
- Confirm the client contact details in the private record, but do not paste the phone number into public AI chat or a public repo file.
- Decide whether a child-safe cleat is needed; if yes, issue a written variation.
- Ian reviews and sends manually; no auto-send.

No quote or client message has been sent. This is a draft for owner approval.

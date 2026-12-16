# Offline Phone Quoter — safe logic extract

Source: `StitchCraft_SA_Offline_Phone_Quoter.html`
https://drive.google.com/file/d/1JMQBicUYpKyZz_UYH7lYZ9cKQjrUPHEN/view

Original file contains real EFT/contact details; they are replaced here with placeholders.

## UI

Three mobile tabs: `1. Quote Calc`, `2. WA Replies`, `3. AI Prompts`. Slate/ochre/cream/green palette. Inputs use a pale yellow field background. Results use cream and green callouts. Copy-to-clipboard buttons and a "Copied!" toast.

## Inputs

Client name, quote #, item/room description, track width mm, finished drop mm, fullness (2.0 tape/wave, 2.1 B&B, 2.3 pinch pleat, 1.05 Roman), usable roll width mm, face fabric R/m, 3-pass lining R/m, hardware R, courier + thread R, bench/fit hours, hourly rate R, Overberg travel zone.

## Calculation logic

```text
drops = max(1, ceil(track_width_mm * fullness / usable_roll_width_mm))
cut_length_mm = finished_drop_mm + 300
face_metres = ceil((drops * cut_length_mm / 1000) * 1.03 * 10) / 10
lining_metres = ceil((drops * (finished_drop_mm + 220) / 1000) * 10) / 10
raw_materials = face_metres * face_cost + lining_metres * lining_cost + hardware
client_materials = raw_materials * 1.15
logistics = courier_and_thread + travel_zone_fee
labour = hours * hourly_rate
quote_total = client_materials + logistics + labour
required_deposit = client_materials + logistics + 0.5 * labour
balance = quote_total - required_deposit
gross_profit = quote_total - (raw_materials + logistics)
```

## Outputs

- Drops, true fullness, cut length mm, face metres, lining metres, gross profit, GP per hour.
- Total quote, deposit, balance.
- WhatsApp quote message with client name, quote ref, dimensions, drops, line totals, total, deposit, balance, EFT placeholder and proof-of-payment placeholder.

## Quick replies and prompts

Deposit request, fast remote window estimate, shared Thursday coastal route, job finished/balance notice, recurring coastal post, voice-note-to-draft-quote, approved-quote-to-job-card, before/after photo post, Friday KPI check. See `knowledge/10_WhatsApp_and_AI_Workflows_REDACTED.md` for redacted copy.

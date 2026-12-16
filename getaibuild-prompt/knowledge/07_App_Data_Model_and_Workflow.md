# App data model and workflow

## Entities

### BusinessSettings
Singleton. Trading name, owner, base/current location, contact placeholders, EFT placeholders, logo, signature, currency, VAT status, quote validity, numbering formats, rates, margin, consumables, travel rate, terms, palette, POPIA preferences, app lock.

### Client
`id`, `display_name`, `business_property_name`, `segment`, `town_zone`, `phone`, `email`, `popia_opt_in`, `opt_in_source`, `opt_in_timestamp`, `referral_source`, `notes`, `repeat_opportunity`, `created_at`, `updated_at`.

### Job
`id` (SC-XXX), `client_id`, `enquiry_date`, `property_business`, `segment`, `town_zone`, `popia_opt_in`, `referral_source`, `service_category`, `requirements_summary`, `measurements_notes`, `photo_attachment_ids`, `fabric_spec`, `quote_id`, `quote_total`, `materials_outlay`, `required_deposit`, `deposit_paid`, `stage`, `due_date`, `balance_due`, `final_paid`, `review_asked`, `repeat_note`, `created_at`, `updated_at`.

### ServiceItem
`id`, `name`, `category`, `guide_labour_price_min`, `guide_labour_price_max`, `bench_hours_min`, `bench_hours_max`, `hourly_rate`, `technical_standard`, `active`, `notes`.

### MaterialPrice
`id`, `supplier`, `item_name`, `unit` (metre, hide, item, sheet, kit), `landed_cost_zar`, `courier_zar`, `last_verified_at`, `source_note`, `active`. Never invent a price; require a source/verification date.

### TravelZone
`id`, `name`, `base_location`, `return_km`, `rate_per_km`, `fixed_fee`, `shared_route`, `credit_threshold`, `active`.

### Quote
`id`, `number` (Q-YYYY-NNN), `job_id`, `client_id`, `issue_date`, `valid_until`, `status`, `title`, `project`, `currency`, `vat_status`, `condition_callout`, `assumptions`, `exclusions`, `logistics_note`, `terms_snapshot`, `settings_snapshot`, `calculation_snapshot`, `subtotal`, `total`, `required_deposit`, `balance_on_completion`, `created_at`, `approved_at`, `sent_at`.

### QuoteOption
`id`, `quote_id`, `option_number`, `label`, `scope`, `provisional_total`, `recommended`, `credited_assessment_fee`, `conditions`, `created_at`.

### QuoteLineItem
`id`, `quote_id`, `option_id` (nullable), `description`, `basis_spec`, `quantity`, `unit`, `unit_cost_rate`, `markup_pct`, `line_total`, `cost_category`, `deposit_eligible`, `labour_half_eligible`, `supplier_source`, `notes`, `sort_order`.

### Invoice
`id`, `number` (INV-YYYY-NNN), `quote_id`, `job_id`, `client_id`, `issue_date`, `due_date`, `status`, `payment_status`, `line_items_snapshot`, `subtotal`, `discount`, `travel`, `deposit_applied`, `balance_due`, `eft_details_snapshot`, `terms_snapshot`, `signature`, `created_at`, `paid_at`.

### InvoiceLineItem
Same shape as QuoteLineItem, plus `invoice_id`.

### Payment
`id`, `invoice_id` or `quote_id`, `job_id`, `amount`, `date`, `method`, `reference`, `type` (deposit, final, part-payment, refund), `cleared`, `confirmed_by`, `note`, `created_at`.

### Expense
`id`, `job_id`, `supplier`, `category`, `amount`, `date`, `attachment_id`, `note`.

### DocumentAttachment
`id`, `owner_type`, `owner_id`, `file_name`, `mime_type`, `local_uri`, `caption`, `contains_private_data`, `created_at`.

### ConsentRecord
`id`, `client_id`, `channel`, `opt_in`, `source`, `timestamp`, `opt_out_phrase`, `note`.

### AuditLog
`id`, `timestamp`, `actor`, `entity_type`, `entity_id`, `action`, `before_hash`, `after_hash`, `note`.

### KpiWeek
`id`, `week`, `week_ending`, `phase`, `enquiries`, `quotes_sent`, `quotes_won`, `service_cash`, `kit_units`, `kit_cash`, `total_cash_in`, `direct_job_costs`, `billable_hours`, `gross_profit`, `gp_pct`, `realised_r_per_hour`, `fixed_overhead`, `net_operating_cash`, `unpaid_completed`, `admin_hours`.

## Status pipelines

Quote: `Draft -> Ready for Review -> Sent -> Approved -> Converted to Invoice`; also `Declined`, `Expired`, `Cancelled`.

Invoice: `Draft -> Sent -> Partially Paid -> Paid`; also `Overdue`, `Cancelled`.

Job: `1-New Enquiry -> 2-Quoted -> 3-Deposit Paid / In Production -> 4-Completed & Paid`; also `On Hold`, `Cancelled`.

Payment status: `Unpaid`, `Deposit Paid`, `Partially Paid`, `Paid`, `Overdue`, `Refunded`, `Written Off`.

## Deposit gate

`canMoveToProduction = deposit_paid >= required_deposit`

If false, show a blocking modal with the shortfall and a "Record payment" action. Do not auto-change status. Record an audit entry when the gate passes.

## Quote-to-invoice conversion

On conversion:
1. Snapshot quote settings, terms, client, line items, option selected and totals.
2. Create invoice with `deposit_applied` equal to cleared deposit payments already linked to the quote/job.
3. Set `balance_due = quote_total - cleared_payments`.
4. Link both records to the same Job.
5. Append audit log entries.
6. Do not send the invoice automatically.

## Historical reproducibility

Every generated PDF stores `settings_snapshot`, `terms_snapshot` and `calculation_snapshot`. Changing a rate later must not alter an existing saved PDF.

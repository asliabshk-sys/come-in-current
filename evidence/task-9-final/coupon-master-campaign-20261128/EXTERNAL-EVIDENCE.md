# External coupon validation packets

The examples below use synthetic values from local verification. Reviewers should supply approved evidence in the authorized system of record and record its reference in the campaign evidence, with credentials, banking details and customer data kept out of the repository.

## Task 1 — GST and statutory invoice review

The customer-scoped Restaurant coupon receipt uses a stable `coupon-receipt:<order-id>` reference. It returns original line price, quantity, discount and allocated tax, order-level eligible item value and funding, taxable value, tax, delivery fee, total, confirmed paid amount and confirmed refunded amount when supported by the stored records. It preserves the existing full-item taxable base and snapshots. Grocery uses its own order and coupon accounting records. The Restaurant receipt is an order receipt.

Synthetic Restaurant pickup example from the checkout fixture, amounts in INR unless shown as paise.

| Field | Fixture value |
| --- | --- |
| Document | Restaurant order receipt |
| Original lines | ₹100 and ₹25 |
| Eligible items and allocated discount | ₹100 eligible, ₹20 applied to first line |
| Funding | ₹20 brand liability |
| Configured taxable value and tax | ₹125 and ₹12.50 at the fixture's configured 10% |
| Line tax | 1,000 and 250 paise |
| Delivery fee and payable | ₹0 and ₹117.50 |
| Confirmed payment and refund at pickup order creation | Both absent |

Separate online fixture records an initial partial refund of 1,234 paise and a processed remainder up to the original captured cash. Both reads use identical original line snapshots.

Obtain written review of supplier and platform identities, GST registration, merchant-of-record model and place of supply. Confirm the applicable rate and tax components, full-item taxable base and effect of platform or sponsor funding, rounding, discount timing and refund credit-note treatment. Confirm required supplier and recipient details, statutory numbering, invoice issuance responsibility and correction procedure before enabling statutory issuance. No statutory identifiers or rates were assigned by this campaign.

## Task 2 — Payment capture and terminal-intent evidence

Record the TEST account context, internal order and coupon campaign references, gateway order and payment references, INR amount, provider capture timestamp and corresponding signed callback or webhook verification reference. Reconcile one transition and one funding movement after duplicate or delayed delivery. Provide provider documentation or written confirmation of a terminal non-capturable state, the relevant order/payment fields and any expected webhook delay. A failed payment attempt, timeout, expiration of the local quote or a provider response without a capture cannot establish that state. Previously linked or uncertain intents remain held for reconciliation under the existing policy.

All tests in this campaign used synthetic fixtures. Genuine Razorpay TEST transactions were not run under the campaign's transaction restriction. No provider confirmation of a terminal unpaid intent was obtained.

## Task 4 — Sponsor authority and settlement

Collect the sponsor legal identity and campaign agreement, the assigned representative's authority, explicit consent for the specific draft, consent timestamp and authorization reference. Match the approved budget, campaign scope, funding shares and any fixed contribution to the campaign snapshot. Document the responsible legal entity for each share and obtain approval for any tax, invoicing or settlement obligations before operational use.

For each claim capture campaign code, sponsor ID, currency, claim reference, gross realized liability, partial and full reversals, net liability, outstanding claims, review disposition and independent statement or settlement reference. The independent evidence must identify the parties, amount, currency, date, settlement result and reference. A recorded or reviewed claim stays pending external verification. In the synthetic mixed fixture, brand liability begins at 1,200 paise, becomes 900 paise after the first partial reversal and reaches zero after the full reversal. Verified settlement stays zero.

## Task 5 — COD payout and restoration

Use the original channel and order, approved refund reference and amount, collection audit reference, cash collected and coupon excluded, approval reason and actor, authorized payout instruction, and independent payout confirmation. The independent evidence must identify the executed payout reference, beneficiary matched in the authorized system, currency, exact approved amount, status and timestamp. Reconcile the payout to the specific approval and collection evidence, then record any permitted restoration separately against the original funding snapshot and reversal history.

The local Grocery fixture verifies collection of 10,900 paise, excludes 2,000 coupon paise and accepts a 4,000-paise approval for external execution. A subsequent claim remains pending external verification. Verified payout execution and evidence authorizing any related restoration are outstanding. Tax, fee and fulfillment adjustments with insufficient evidence remain in review under the current policy.

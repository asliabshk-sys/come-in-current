# Coupon integration and recovery

Baseline local and remote `work` matched `f8cedd2eb3920bbeb7d775811719bde2d5643dc2`. The retained application uses the existing patch delivery architecture. Apply `patches/task9-six-coupon-workflows.patch` after the global item-base patch.

The audit found a Grocery cash-only campaign path, independently configured Restaurant tax, payment capture and refund persistence transactions in both modes, and no verified COD refund execution rail or statutory invoice issuance interface for this feature. The integration reuses those boundaries. Grocery and Restaurant share item-only coupon calculation, customer checks, integer amount allocation and the campaign budget transaction. The commission and general settlement calculations are unchanged. A discounted Restaurant quote preserves the configured tax base and shows the receipt breakdown both before payment and in order details.

Online checkout reserves the campaign balance and count when a customer confirms the online order. Verified capture, rather than a frontend callback, transfers the hold to spend within the existing payment transaction. An expired reservation without a provider intent cancels safely and releases the hold, and Grocery stock is restored through the existing stock routine. An existing, uncertain or retriable provider intent requires review. A transient signed failure does not authorize release. Reconciliation exposes counts while retaining liability and payment data.

Seller funding consent is scoped to an exact Grocery draft and current owning shopkeeper. A seller-configured shop-wide cap and the individual campaign cap are checked atomically, including concurrent spends on different campaigns. Admin records brand authorization references. Existing financial audit documents hold immutable funding movements, separate shop and brand identifiers, per-funder paise allocations, and recorded liability status. No amount is deducted from a shop or transferred from a brand. Partial restoration uses stored original line funding and a matching processed provider refund on the order. Full restoration subtracts prior partial reversals before restoring the balance. No cash is modified by the coupon accounting endpoint. For COD, the read-only basis requires matching cash collection logs and the confirmed order payable.

## APIs

- Admin POST `/api/admin/financial/promotion-drafts/{draft_id}/activate-coupon` extends legacy activation with channel and per-campaign online and restoration flags.
- Shopkeeper PUT `/api/seller/financial/coupon-budget/{shop_id}` records an aggregate budget and redemption cap without moving money or allowing reductions below recorded usage.
- Shopkeeper GET `/api/seller/financial/coupon-drafts/{shop_id}` and POST `/api/seller/financial/promotion-drafts/{draft_id}/authorize-coupon-funding/{shop_id}` use existing shop ownership.
- Admin GET `/api/admin/financial/coupons/{code}/funding-ledger`, POST `/api/admin/financial/coupons/{channel}/{order_id}/partial-restoration`, and GET `/api/admin/financial/coupons/{channel}/{order_id}/cod-refund-basis`.
- Restaurant quote and order accept optional `coupon_code`. Coupon orders require the matching server quote fingerprint. Legacy order requests continue to use the previous checkout path.
- Existing Admin coupon listing and reconciliation include reservation data and mixed funding. Admin, Seller dashboard and Restaurant checkout/order details extend their existing UI.

## Storage and rollback

The changes add optional fields to existing order, draft and audit documents, and a sparse reservation expiry index in each existing order collection. No collection, destructive migration, data reset or backfill is required. Stable draft, order, provider and refund identifiers protect replays. The code uses original receipt allocation rather than mutable current campaign terms for reversals.

Before reverting source on a deployed system, stop new expanded activation and pause affected campaigns. Reconcile in-flight and uncertain reservations and preserve funding and refund evidence. Keep a compatible deployment for outstanding coupon-linked payment events. Do not drop audit records or rewrite active receipts. Independently verify provider event behavior, GST and statutory documents, sponsor/shop settlement arrangements, and COD refund evidence before operational rollout. [Policy register](POLICY-REGISTER.md)

## Four-task continuation

The clean local and remote baseline was `25f901aec05e791cab65d57f1956a2bc10b8d96d`. Apply `patches/task9-final-four-coupon-workflows.patch` after the six-workflow patch.

- Restaurant coupon orders store original line amounts and allocable tax in paise. The total tax uses the existing configured full-item taxable value. The breakdown is a stable, read-only order receipt, including actual recorded paid or cash amounts only when authoritative evidence matches. It does not issue a statutory tax invoice. The CBIC index access attempt returned HTTP 403 from the environment proxy. No tax rule or commission payer changed.
- Admin TEST reconciliation reads the provider order and its captured payments through authenticated GET endpoints. It validates the stored gateway order ID, amount and currency before using the existing capture transaction. No captured payment or mismatched evidence leaves the reservation held. Existing intent creation marks payment pending. The expiry worker flags held intents and releases no-intent cases, while a verified full refund of a captured but unredeemed reservation can release its budget. A local timer or failed attempt never releases a potentially capturable hold.
- Admin binds a brand representative to an exact unpublished draft. The assigned account acknowledges the exact funding reference. Reassigning invalidates consent and changes are audited. Activation requires matching consent for new brand campaigns. Existing active campaigns retain their records. Brand liability reconciles original captured/cash redemption funding against full and partial reversals. Settlement claims support partial amounts and unique references, capped by the outstanding liability at recording time. Reversals can expose excess claimed evidence for review. The workflow never marks a claim paid or initiates a transfer.
- Quantity restoration uses original unit counts, cash net, tax where expressly selected, and the per-funder allocation. Cumulative integer slices cap quantities and conserve rounding paise across repeated events. Historic receipts without a quantity snapshot retain whole-line-only restoration. Verified provider cash must exactly match the original net lines and any selected original item tax. Fee mismatches or missing tax evidence remain in review. COD approvals are transactionally capped against matched cash-collection evidence, use distinct idempotent references, and stay pending verified payout. Coupon value is excluded from cash. Approving a COD case does not restore funds or mark a payout executed.

### Additional API inventory

- Owner-scoped GET `/api/restaurant/orders/{order_id}/coupon-receipt`.
- Admin TEST POST `/api/admin/financial/coupons/{channel}/{order_id}/reconcile-payment`.
- Admin POST `/api/admin/financial/promotion-drafts/{draft_id}/brand-representative`, assigned-account GET `/api/financial/brand-coupon-drafts/mine` and POST `/api/financial/promotion-drafts/{draft_id}/authorize-brand-coupon`.
- Admin GET and POST `/api/admin/financial/coupons/{code}/brand-settlement`.
- Admin POST `/api/admin/financial/coupons/{channel}/{order_id}/cod-refund-review`. The existing partial-restoration API also accepts original line quantities and optional original item tax evidence.

### Database, security and rollback

The patch adds optional snapshots to existing orders, consent and pending-evidence fields to existing promotion documents, and audit entries with deterministic IDs. It uses the existing MongoDB primary-key uniqueness and transactions. No new index, collection, destructive migration, or rewrite of historical records was needed. Authorization checks preserve existing Admin, customer and seller roles. Requests never accept caller-provided capture success. Brand and COD monetary claims remain distinct from externally verified payment. New Admin actions and representative consent are available in the existing UI.

Before deploying an earlier binary, pause new activity for affected campaigns and reconcile open payment holds and pending approvals. Preserve original receipts, brand consents, funding and COD evidence. Keep the new code active for orders with partial-quantity reversals until their refund workflow closes, because older code does not understand quantity allocation history. Do not reissue a receipt, replay a payout, delete evidence or modify historic balances during rollback.

## Final continuation from `9cb6793b8a9a8ac7594708acdb27904dac0411ed`

The source patch is [task9-coupon-evidence-reconciliation.patch](../../../patches/task9-coupon-evidence-reconciliation.patch), applied after the previous four-workstream patch.

| Workstream | Change |
| --- | --- |
| Restaurant receipt | Existing customer-scoped receipt adds `confirmed_refunded_paise`. Processed provider records must reconcile to both payment and order totals within captured cash. The app displays a confirmed refund when available, alongside the original receipt reference and snapshots. |
| Online reservation | Existing Admin TEST reconciliation appends actor, timestamp and result to `financial_audit`. Errors preserve the hold, including mismatched amount, currency and provider order. A failed payment attempt can still be followed by capture of the same gateway order, so an unresolved provider intent stays in reconciliation. |
| Brand settlement | Admin POST `/admin/financial/coupons/{code}/brand-settlement/review` records `under_review` or `rejected` with a reason and campaign/brand linkage. Rejection atomically decrements the pending claim total exactly once. Original evidence remains auditable. |
| COD refund | Admin POST `/admin/financial/coupons/{channel}/{order_id}/cod-refund-review/{approval_reference}/payout-evidence` records an INR claim against the exact approved amount and linked collection evidence. A transaction records the approval link and globally unique reference using existing MongoDB document IDs. The response remains `pending_external_verification` with coupon restoration pending. |

The change reuses `financial_policy_drafts` and `financial_audit`. Review version and evidence fields are additive. Existing MongoDB primary keys enforce claim identity and approval uniqueness. No backfill, new collection or index is required. Under a software rollback, keep the financial audit records and campaign counters. Revert this patch before rebuilding and redeploying the prior source. An operator should reconcile recorded claims before retrying reviews. Preserve existing receipt snapshots, funder allocations, tax rules and all historical totals.

Local checks use a disposable MongoDB replica set and synthetic payment events. Scope still awaiting genuine evidence is listed in [EXTERNAL-VALIDATION.md](EXTERNAL-VALIDATION.md).

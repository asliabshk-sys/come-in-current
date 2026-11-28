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

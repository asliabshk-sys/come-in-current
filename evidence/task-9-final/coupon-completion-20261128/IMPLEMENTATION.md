# Coupon completion within the approved scope

The audit identified working Grocery cash coupon checkout with transactionally linked stock, quote, order and budget, plus scoped cancellation release and lifecycle controls. It identified missing audited draft revision, explicit per-receipt funding attribution, and Admin notification when campaign limits are reached. Restaurant and online integrations and broader financing and refund allocations require the owner decisions listed separately.

The patch changes `backend/server.py`, `backend/tests/test_task9_coupon_checkout.py` and `frontend/app/admin.tsx`. No other Task 9 module is changed. The new Admin POST at `/api/admin/financial/promotion-drafts/{draft_id}/revise-grocery-coupon` reuses existing draft validation and transaction handling. It adds a revision with a reason and blocks activation of the predecessor. The campaign list adds limits and funding data used by the existing Admin screen. Existing checkout payloads remain valid. Additive receipt and audit fields are written for new events only. No collection, index, backfill or database reset is required.

Apply `patches/task9-coupon-approved-scope-completion.patch` after the current Task 9 patch series. If reverting a deployment, retain archived drafts, receipts, notices and audit records. Before deploying an earlier binary, pause campaigns associated with revised drafts and ensure predecessor drafts cannot be activated during rollback. Do not manually restore balances or replay notices.

[Policy register](POLICY-REGISTER.md) · [Approval handoff](OWNER-DECISIONS.md) · [Test evidence](TESTS.md)

## Global coupon item base

Baseline `c6e4b3eb911a889af081afc32eb4af6a0e09d883` matched local and GitHub `work` before edits. Apply `patches/task9-global-coupon-item-base.patch` after the approved coupon scope patch.

The audit traced the coupon field from Expo Grocery checkout through the FastAPI quote, preflight and transactional order revalidation. The existing campaign selector already sums eligible line values. The item-only helper now makes that calculation independent of total payable. The quote application checks the discount against order item value, subtracts it from items and carries forward the existing other payable components. Checkout labels the server-provided value as an item discount. The one-paise minimum is preserved after the item calculation. No API schema, database, index, payment adapter, settlement logic or tax rule changes are needed.

Restaurant quote and order pricing use their existing calculator without coupon redemption. Grocery online is excluded by the existing cash-only guard. No separate POS or assisted coupon implementation was found. Shop/brand/mixed funding, online/Restaurant redemption, and new refund execution stay disabled. No commission amount or payer was added or changed. Before enabling a taxable coupon channel, validate the taxable base, rounding, invoice treatment and funder reporting with the responsible professionals. Reverting the source patch requires no data migration.

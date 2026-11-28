# Coupon System recovery and verification — 28 November 2026

The retained `/workspace/task4-source` directory was absent. The local `/workspace/come-in-current` checkout held an older revision. An isolated checkout at `/workspace/coupon-campaign` verified that GitHub `work` still pointed to `90c3eebc35c1be1f3984c23a5f543581df80e413`.

## Recovered source

The 22 November sanitized archive tracked at the checkpoint verified against SHA-256 `4cb8a397bee482b263e9b2f3ccf60d5818d20b42ecd60ef6c2bcc9fe6b041e33`. It is the recorded continuation snapshot. The November 15 archive and the older extracted workspace were preserved.

The archive was extracted to `/workspace/coupon-recovered`. Apply [the ordered patches](patch-order.txt) from the repository to a fresh extraction of the same archive. Use `git apply --check` before each application. The patch order starts with the seller dashboard patch because the earlier continuation and transaction-retry patches preceded the sanitized snapshot. A second extraction accepted the entire recorded sequence and matched all 296 recovered backend and frontend files byte for byte. The earlier `/workspace/task4-source` tree was unavailable for a direct comparison.

The saved evidence-reconciliation patch passed a reverse check against the reconstructed source before the new fix. The new patch passed a forward check against that source and a reverse check against the finished recovery.

## Task 2 fix

The Admin Razorpay reconciliation endpoint checked terminal coupon accounting states before checking the payment method. It could return `verified_redeemed` and write a Razorpay reconciliation audit entry for a cash or pickup order. The regression test reproduced HTTP 200 with `verified_redeemed` for a Restaurant pickup coupon order.

The endpoint now requires the Razorpay payment method recorded for its channel before any audit, provider lookup or capture. Regression coverage checks HTTP 409 and the absence of a payment-reconciliation audit entry for Restaurant pickup and Grocery COD. Existing positive and failure cases still exercise online capture and reservation handling. The change is confined to the Admin online payment route and its test. [Source patch](../../../patches/task9-coupon-reconciliation-online-only.patch)

## Local verification

MongoDB 7.0.45 ran as a separate loopback-only, single-member `rs0` replica set with disposable databases. The local FastAPI regression server and account fixtures used that replica set. Coupon payment events used fixtures.

- Full backend regression passed 710 tests with zero failures and one skip for unavailable object storage. Pytest reported 11 dependency and framework warnings. [Full regression log](full-backend.log)
- Focused backend suite passed 77 tests, including coupon, pricing, payment race, webhook, refund and integration contracts.
- Two restart and replay scenarios passed. They covered persisted terminal state and reconciliation, and exactly-once unpaid cancellation after restart.
- TypeScript, targeted ESLint and Expo web export passed. The additional patch affects only Python source and tests.
- A direct check of the Restaurant receipt with an ₹8.03 line returned 803 paise using the existing Decimal-based conversion. The temporary assertion for that investigation was reverted.

## Status and external evidence

| Coupon task | Status | Remaining evidence |
| --- | --- | --- |
| 1. Receipt, GST and invoice | Implemented, external validation pending | Written GST treatment and approved statutory invoice issuance |
| 2. Online reservation and capture | Partially completed | Genuine Razorpay TEST capture and signed event evidence, plus provider-confirmed terminal evidence before releasing a linked unpaid intent |
| 4. Brand and mixed funding | Implemented, external validation pending | Verified sponsor authority and independent settlement proof |
| 5. Partial and COD refunds | Partially completed | Independently verified COD payout and corresponding restoration evidence |

Tasks 3 and 6 retain their completed and verified statuses. No provider transaction, payout, settlement or production operation was performed. The local checkpoint and patch are available for review. The isolated checkout and remote `work` still point to the original committed SHA, and the continuation changes are in the local working tree. [External validation register](../coupon-six-tasks-20261128/EXTERNAL-VALIDATION.md)

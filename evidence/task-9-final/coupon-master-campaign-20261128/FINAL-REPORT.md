# COME-IN Coupon System master campaign

## A. GitHub recovery checkpoint

The starting commit on `asliabshk-sys/come-in-current` branch `work` was `90c3eebc35c1be1f3984c23a5f543581df80e413`. Recovery commit `519394af84ea54820b2f7bf5b58fb4c64515c20d` was pushed as a fast-forward and verified against the remote before feature work began.

The repository stores recoverable source as the checksum-verified sanitized archive and ordered patches. The online-only fix was already integrated into the recovered source at `/workspace/coupon-recovered`. Replaying the completed patch sequence produced byte-for-byte agreement across all 296 backend and frontend source files. The [recovery checkpoint](RECOVERY-CHECKPOINT.md) identifies the included evidence and fresh baseline. [Final patch order](final-patch-order.txt) · [Implementation patch](../../../patches/task9-coupon-master-evidence-integrity.patch)

## B. Task status

The final implementation modifies only `backend/server.py` and `backend/tests/test_task9_coupon_checkout.py` through the continuation patch. The restart harness and evidence are stored in this report directory. The common focused and full-suite results, failures and skip are recorded in Section D.

| Task | Status | Local work and verification | Remaining implementation or evidence |
| --- | --- | --- | --- |
| 1. Receipt, GST and Invoice | IMPLEMENTED — EXTERNAL VALIDATION PENDING | Restaurant receipts use the original taxable amount, line tax, funding, discount and order reference. Refund display requires matching order and payment evidence and suppresses disputed records. Tested original receipt, unauthorized access, partial and full synthetic refunds, replay and snapshot stability. Grocery refund accounting uses its own order and payment records. | Written GST review of the calculation and document model, then approval of statutory invoice and correction procedures before issuing invoices. |
| 2. Online Reservation and Payment Capture | PARTIALLY COMPLETED | Preserved COD and pickup rejection. Spent-coupon replay now requires a linked paid INR Razorpay record with matching cash totals and no conflicting reconciliation or reversal state. Capture commit failures produce a review audit. Verified online eligibility, mismatch, duplicate capture, failed and expired reservations, synthetic signature and webhook checks and restart replay. | Genuine Razorpay TEST capture and signed event evidence supplied from an authorized test run. Provider confirmation of terminal non-capturable linked unpaid intent before enabling a new cutoff. |
| 4. Brand and Mixed Funding | IMPLEMENTED — EXTERNAL VALIDATION PENDING | Claim replay reads the current campaign liability and exposes rejection without reopening the claim. Existing represented sponsor consent, cap and authorization controls remain in force. Tested missing authority, cap, competing claims, rejection, and liability reduction after partial and full funding reversal. | Verified sponsor and representative authority, campaign agreement, and independent settlement evidence before any verified settlement is recorded. |
| 5. Partial and COD Refunds | PARTIALLY COMPLETED | Partial restoration now reconciles total provider refund evidence against both stored records and rejects disputed evidence. Refunded quantities and tax remain governed by the original snapshots. Tested mismatches, duplicate and conflicting selections, partial and full reversals, pending-only COD collection-linked claims, and mixed funding replay across API restart. | Independent COD payout proof and approved associated restoration evidence. Unapproved fee, tax and partial-fulfillment adjustments stay in review. |

## C. Protected tasks

Coupon Tasks 3 and 6 remain COMPLETED AND VERIFIED. Shop-funded campaign policy and invalid or ineligible coupon behavior were preserved. Existing positive shop funding, ownership, cap, validation and invalid coupon cases ran in the regression suite.

## D. Fresh test evidence

The existing offline test suite uses synthetic credentials and a disposable MongoDB 7.0.45 replica set. Commands below ran on the recovered application. The full suite uses a disposable demo seed and the loopback FastAPI base on port 8309 with catalogue parser dependencies installed. Both backends were started with test mode and only disposable databases.

| Check | Fresh result | Exit | Log |
| --- | --- | --- | --- |
| Recovery baseline | 77 passed, zero failed, zero skipped | 0 | [Baseline](baseline-focused.log) |
| Added assertions against pre-fix source | 3 passed and 1 failed because replaying a rejected claim omitted its current disposition | 1 | [Pre-fix reproduction](before-fix.log) |
| Final coupon and related regression | 77 passed, zero failed, zero skipped | 0 | [Focused](final-focused.log) |
| Final full backend | 710 passed, zero failed, one skipped because object storage was unavailable | 0 | [Full backend](final-full-backend.log) |
| Existing restart scenarios | Two checks passed | 0 | [Restart](final-restart.log) |
| Partial refund restart | Identical replay after two API processes, one funding movement, changed quantity rejected | 0 | [Partial restart](final-partial-restart.log) |
| TypeScript and targeted ESLint | Both passed | 0 each | [TypeScript](final-typescript.log) · [ESLint](final-eslint.log) |
| Expo web export | Export completed | 0 | [Expo](final-expo.log) |

The baseline and final focused commands are identical. The issue reproduction used only the coupon checkout module with the new assertions and the pre-fix application code.

```bash
python -m pytest -q -n 0 --tb=short backend/tests/test_task9_coupon_checkout.py
python -m pytest -q -n 0 --tb=short backend/tests/test_task9_*.py backend/tests/test_restaurant_pricing.py backend/tests/test_shared_system_integration_contract.py backend/tests/test_{grocery,restaurant}_capture_transaction_offline.py backend/tests/test_grocery_refund_local_integration.py backend/tests/test_restaurant_refund_webhook_transaction_offline.py backend/tests/test_payment_webhook_local_integration.py backend/tests/test_final_payment_transition_races.py

# Run the following with COMEIN_TEST_BASE_URL and EXPO_PUBLIC_BACKEND_URL set
# to the disposable loopback fixture app.
python backend/tests/seed_preview_test_accounts.py
mapfile -t suites < <(rg --files backend/tests | rg '/(test_.*|backend_test)\.py$' | rg -v '(test_preview_runtime_e2e|test_batch_5task_runtime)\.py$' | sort)
python -m pytest -q -n 0 -ra --tb=short backend/tests/test_preview_runtime_e2e.py backend/tests/test_batch_5task_runtime.py "${suites[@]}"

cd /workspace/coupon-recovered/backend
python /workspace/coupon-campaign/evidence/task-9-final/coupon-funding-20261123/restart.py
python /workspace/coupon-campaign/evidence/task-9-final/coupon-master-campaign-20261128/restart-partial-refund.py

cd /workspace/coupon-recovered/frontend
./node_modules/.bin/tsc --noEmit
./node_modules/.bin/eslint app/admin.tsx app/seller/dashboard.tsx app/restaurant/checkout.tsx 'app/(tabs)/account.tsx' 'app/restaurant/orders/[id].tsx'
env HOME=/tmp/comein-coupon-run/expo-home EXPO_OFFLINE=1 EXPO_NO_TELEMETRY=1 CI=1 EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8309 ./node_modules/.bin/expo export --platform web --max-workers 2 --output-dir /tmp/comein-coupon-run/master-web
```

## E. External validation blockers

The supporting packet records synthetic examples and required references for qualified GST review and statutory issuance, genuine Razorpay TEST capture and signed events, terminal-intent confirmation, sponsor and representative authorization, independent settlement, verified COD payout and associated restoration. No provider transaction, real refund, payout or settlement was executed. [External evidence packets](EXTERNAL-EVIDENCE.md)

## F. GitHub safety

The recovery checkpoint precedes the final implementation checkpoint. The campaign uses the existing branch and fast-forward Git pushes. The original archive, historic patches and prior committed evidence remain in history. The final commit preserves the tested source delta and evidence using the repository's existing archive-and-patch layout. Generated dependencies, database contents, frontend builds, local fixture settings and credentials stay outside Git.

## G. Overall status

**PARTIALLY COMPLETED.** The approved local findings were fixed and tested. The outstanding external evidence determines whether the four tasks can receive full completion status.

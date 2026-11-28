# Six-task verification evidence

All payment and refund events in the coupon integration test were fabricated local fixtures supplied to the existing trusted persistence adapters. No gateway transport, native tests, genuine payment instrument, financial transfer or production database was used. The MongoDB-backed fixtures use disposable databases at loopback.

| Check | Result |
| --- | --- |
| Checkout and finance focused suite | 71 passed, 0 failed, 0 skipped before shop-wide cap addition. Included existing authorization, application source contracts, transaction and payment race suites. |
| Coupon focused suite with shop-wide caps | 3 passed, 0 failed, 0 skipped. The main integration test covers multiple HTTP and MongoDB scenarios. |
| Final full serial backend regression | 709 passed, 0 failed, 1 skipped because external object storage was unavailable at `backend/tests/backend_test.py:397`. 11 dependency/framework warnings in 122.85 seconds. |
| Restart and replay | 2 checks passed for legacy campaign receipts and closed-campaign cancellation restoration. |
| Frontend | TypeScript, targeted ESLint and Expo web export passed on the expanded app. |
| Source patch | Forward and reverse checks passed. |
| Genuine Razorpay, COD refund execution, GST invoice issuance and sponsor settlement | BLOCKED by the external prerequisites in the [policy register](POLICY-REGISTER.md). |

The integration fixture verifies Grocery cash, Restaurant cash and mocked online use in both modes. It checks item-only checkout, mixed eligible items, stored tax and receipt, forged quote rejection, shop consent and limit enforcement across two campaigns, brand and mixed funding, deferred ambiguous timeout, safe no-intent expiry, transaction rollback, capture replay, delayed failure, refund allocation and remaining-balance restoration. COD tests verify cash proof and exclude coupon value from the refund basis.

Early full runs found missing coupon-helper guards in pre-existing non-coupon AST-based payment tests and a Restaurant source contract for the non-coupon quote call. The intermediate results were 694 passed and 15 failed, then 708 passed and 1 failed, then 707 passed and 2 failed, each with one external object storage skip. The original non-coupon path and guards were restored without changing those tests. The next full run passed 709 tests with one object storage skip before the aggregate shop cap was added.

## Commands

Use the retained application and the existing disposable local test settings. Start FastAPI on loopback port 8301 with a seeded disposable database for the full suite.

```bash
python -m pytest -q -n 0 --tb=short backend/tests/test_task9_coupon_checkout.py
python -m pytest -q -n 0 --tb=short backend/tests/test_task9_*.py backend/tests/test_shared_system_integration_contract.py backend/tests/test_{grocery,restaurant}_capture_transaction_offline.py backend/tests/test_grocery_refund_local_integration.py backend/tests/test_restaurant_refund_webhook_transaction_offline.py backend/tests/test_payment_webhook_local_integration.py backend/tests/test_final_payment_transition_races.py
python ../come-in-current/evidence/task-9-final/coupon-funding-20261123/restart.py
mapfile -t suites < <(rg --files backend/tests | rg '/(test_.*|backend_test)\.py$' | rg -v '(test_preview_runtime_e2e|test_batch_5task_runtime)\.py$' | sort)
python -m pytest -q -n 0 -ra --tb=short backend/tests/test_preview_runtime_e2e.py backend/tests/test_batch_5task_runtime.py "${suites[@]}"
cd frontend
./node_modules/.bin/tsc --noEmit
./node_modules/.bin/eslint app/admin.tsx app/seller/dashboard.tsx app/restaurant/checkout.tsx 'app/restaurant/orders/[id].tsx'
EXPO_NO_TELEMETRY=1 EXPO_OFFLINE=1 EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8301 CI=1 ./node_modules/.bin/expo export --platform web --output-dir /tmp/coupon-six-verified-web
```

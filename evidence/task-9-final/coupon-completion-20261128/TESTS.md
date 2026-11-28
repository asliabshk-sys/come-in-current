# Fresh coupon verification

All writes used disposable MongoDB databases on loopback and synthetic accounts. No production credentials, live payments, real refunds or native device work were used. Test scopes overlap. The updated focused integration test adds assertions for revision permissions, concurrent edit replay, activation of superseded drafts being denied, recorded funding integrity, Admin notification, payment evidence, stale quote repricing, customer and global usage limits, and the Restaurant and online channel restrictions.

| Suite or check | Result |
| --- | --- |
| Baseline focused coupon suite | 1 passed, 0 failed, 0 skipped |
| Final focused coupon suite | 1 passed, 0 failed, 0 skipped. The single test covers multiple HTTP and MongoDB scenarios. |
| Fresh full serial backend regression | 707 passed, 0 failed, 1 skipped. External object storage unavailable at `backend/tests/backend_test.py:397`. 11 dependency/framework warnings in 117.04 seconds. |
| Restart and replay | 2 checks passed, including terminal campaign persistence and recovery of an eligible unpaid cancellation exactly once |
| Chromium Admin | 4 checks passed for draft revision, activation, pause and reconciliation |
| Frontend | TypeScript, targeted ESLint and Expo web export passed |
| Forward and reverse source patch | Both checks passed |

The first expanded fixture used a 15-character idempotency key that the existing API rejects before checkout. It caused one failure in the initial full run. The key was corrected to satisfy the existing minimum. The final focused suite also runs independent global-limit and stale-price cases.

## Commands

From the retained application, load the existing disposable local test environment and use its Python executable.

```bash
python -m pytest -q -n 0 --tb=short backend/tests/test_task9_coupon_checkout.py
python ../come-in-current/evidence/task-9-final/coupon-funding-20261123/restart.py
mapfile -t suites < <(rg --files backend/tests | rg '/(test_.*|backend_test)\.py$' | rg -v '(test_preview_runtime_e2e|test_batch_5task_runtime)\.py$' | sort)
python -m pytest -q -n 0 -ra --tb=short backend/tests/test_preview_runtime_e2e.py backend/tests/test_batch_5task_runtime.py "${suites[@]}"
cd frontend
./node_modules/.bin/tsc --noEmit
./node_modules/.bin/eslint app/admin.tsx app/checkout.tsx
EXPO_NO_TELEMETRY=1 EXPO_OFFLINE=1 EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8293 CI=1 ./node_modules/.bin/expo export --platform web --output-dir /tmp/coupon28-web
```

The serial regression used a seeded FastAPI instance on loopback port 8295. For [Chromium](browser.py), use the exported web app on loopback 8294 and the seeded API at 8293. Set `DB_NAME=comein_disposable_coupon28_browser` and use the existing synthetic Admin fixture credentials. Run the script with a Python environment containing Playwright and PyMongo.

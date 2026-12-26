# Phase 6 test evidence — 26 December 2026 IST
Actual tests on recovered source; synthetic accounts only. Start a clean local environment, no production env file, APP_ENV=test, CHAND_PREMIUM_TEST_GRANTS=1, random synthetic JWT/admin passwords generated in memory, MONGO_URL=localhost disposable, COMEIN_RUN_LOCAL_PAYMENT_TESTS=0, AI variables blank. Python 3.12.16, MongoDB 7.0.45, Chromium 158.0.8127.0, TypeScript 6.0.3, ESLint 9.25.0, Expo 58.0.17. Dependencies installed in separate scratch environment; legacy emergentintegrations==0.2.2 unavailable, not removed from manifest.
| Suite | Count | Passed | Failed | Skipped | Blocked / excluded | Actual evidence |
|---|---:|---:|---:|---:|---|---|
| Initial fresh focused | 100 | 100 | 0 | 0 | 0 | Phase 6 focused prior to final index test |
| Final focused incl inventory | 112 | 112 | 0 | 0 | 0 | focused-final.log, 28.87 s |
| Initial broad offline | 692 | 651 | 4 | 37 | 4 excluded runtime modules | full-offline-initial-failures.log; 85 vs 86 new index |
| Final broad offline | 692 | 655 | 0 | 37 | 4 excluded runtime modules (counts not claimed) | full-offline-final.log, 78.82 s |
| Real Mongo readiness | 1 multi-assert scenario | 1 | 0 | 0 | 0 | real-regression-final.log primary/commit & rollback |
| Actual live API/Mongo and browser | 6 multi-assert scenarios | 6 | 0 | 0 | 0 | real-regression-final.log and case logs, not count of individual tests |
| TypeScript | 1 command | 1 | 0 | 0 | 0 | final-frontend-checks.log |
| Scoped ESLint | 1 command | 1 | 0 | 0 | whole repo lint not claimed | final-frontend-checks.log |
| Shopping and party planner | 2 script commands | 2 | 0 | 0 | 0 | final-shopping.log, final-party.log |
| Expo Web export | 1 command | 1 | 0 | 0 | 0 | final-frontend-checks.log |
| Chromium actual exported Web smoke (mock API) | 1 multi-assert scenario | 1 | 0 | 0 | 0 | web-smoke-final.log, page errors 0 |
| Android / iOS devices | NOT RUN | — | — | — | Owner environment | device checklist |
| Hosted AI / push / real payments | NOT RUN | — | — | — | approval/credentials; real payment prohibited | external checklist |
Counts overlap; do not sum focused + broad as unique tests. Warnings (20 focused/27 broad) include existing pytest deprecation and FastAPI startup deprecation; no failures in final run. Initial broad 4 failures attributable to exact inventory count increased from 85 to 86; updated inventory test to assert exact new nonunique compound index and expected count, not suppress regressions. Four broad module exclusions remain distinct from 37 pytest skips: test_batch_5task_runtime.py, test_iter_notifications_admin_measured.py, test_preview_runtime_e2e.py, test_task5_live_mongo_transactions.py. They require their own full integration orchestration/runtime; not counted as passed. Payment tests not enabled.
## Commands (from recovered app root unless noted)
```sh
PYTHONPATH="$PWD:$PWD/backend" python -m pytest -q -n0 backend/tests/test_chand*.py backend/tests/test_catalogue_chand_adapter.py backend/tests/test_provider_adapter_contracts.py backend/tests/test_mongo_portability_tool.py
PYTHONPATH="$PWD:$PWD/backend" python -m pytest -q -n 4 backend/tests --ignore=backend/tests/test_batch_5task_runtime.py --ignore=backend/tests/test_iter_notifications_admin_measured.py --ignore=backend/tests/test_preview_runtime_e2e.py --ignore=backend/tests/test_task5_live_mongo_transactions.py
cd frontend
npm run typecheck
./node_modules/.bin/eslint src/lib/chand-shopping.ts app/chand.tsx 'app/(tabs)/_layout.tsx' 'app/(tabs)/chand-ai.tsx'
node scripts/test-chand-shopping.cjs
node scripts/test-chand-party-planner.cjs
EXPO_OFFLINE=1 EXPO_NO_TELEMETRY=1 npm run build:web
```
Backend invoked through workspace .venv/bin/python with isolated env described above; initial focused 100 before explicit 12 portability-test assertions included; final source same runtime as real scenarios except test-only updated inventory. Expo bundled API local port 8766 for actual browser and mocked API intercepted in smoke. From workspace root: `.venv/bin/python phase6-logs/real_runner_final.py` and `.venv/bin/python phase6-logs/web_smoke.py`. Copy runner and fixture files from evidence per source recovery doc. Actual case exit codes 0 for qr-consent, refund-periods, deletion-worker, notice-rollback, accounting-live and browser-family. Runner uses fresh random local dbpath, loopback-only replica, no real payment and no provider. Runner prints each child status; check all child statuses, not just runner exit.
## Evidence boundaries
Actual DB receipts seeded synthetic, not production payment provider validation. Mongo pre/post state, duplicate paid capture and refund exclusions, concurrent independent receipts, aborted transaction unchanged, reward Unallocated, confirmed current/prior totals and consent, genuine QR decode and actual browser file download. Chromium Family web tests used real local HTTP/Mongo; separate text-shopping smoke was intercepted mock API. Full native, provider, release, and all uncovered edge cases remain open. No secrets or raw database dumps retained in repository.

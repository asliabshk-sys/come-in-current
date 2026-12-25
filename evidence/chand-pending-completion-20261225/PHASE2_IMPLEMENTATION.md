# Phase 2 — safe local implementation
Parent source: 7e675085360e9f90f74e65fd4845abde890be055; Phase 1 remote evidence: 0aae98a2bdc0d1911432b5fc9d035de396c6a198.

Apply patches/chand-pending-local-safeguards-20261225.patch LAST after the ten Chand patches in RECOVERY.md. A scoped local baseline was used solely to form the patch; no recovered archive was overwritten. Reverse check and forward replay in an isolated baseline of all seven touched files passed; all replayed bytes matched.

Changes:
- backend/chand_family_accounting.py: reject unverified reward/loyalty/credit/coupon adjustments even if accidental arithmetic balances; validate refund evidence shape, positive integer paise, exact coupon identity and quantity/audit shape. Preserve independent event allocation and unallocated accounting.
- backend/chand_family_documents.py: preserve multilingual/report text, replace prohibited XML controls, format PDF currency using integers (including negative balances), retain literal XLSX text.
- backend/chand_family.py: private no-store responses for invite secret/preview and report; previous-month validation and canonical date formatting. Existing QR flow, UI and financial scope unchanged.
- backend/chand_premium.py: representability boundary months return 422, not server error.
- frontend/src/lib/chand-shopping.ts: bounded exact Punjabi pantry aliases, Gurmukhi digits, unit and pack quantities, conjunction/price comparison. No visual changes, new input modes or remote model changes.
- backend/tests/test_chand_pending_safeguards.py and frontend/scripts/test-chand-shopping.cjs: synthetic malformed evidence, exact integer export, mixed language labels, QR decode/recipient/expiry/revoke/replay, consent, local notification threshold/dedup/retry and billing guard checks. New API tests use actual FastAPI routers, mocked account/storage/transactions, not MongoDB; require pypdf and zxing-cpp in local test environment.

Fresh verification: focused first run 22 passed, 1 failed because synthetic example.invalid is rejected by email validation; corrected ONLY fixture to reserved example.com and rerun 23 passed. Extended focused regression 73 passed, 8 dependency/deprecation warnings. Deterministic shopping test and party planner (11 assertions) pass. No native, production payment or hosted AI execution. See Phase 3/5 for regression status and actual process blockers. No new Offline ledger, push provider, erasure policy, real billing or artwork replacement introduced.

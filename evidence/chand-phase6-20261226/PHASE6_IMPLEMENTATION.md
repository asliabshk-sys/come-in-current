# Phase 6C/F/G/J/K — local safeguards and real integration regression
26 December 2026 IST. Parent 0748a0be0a982fc8cfbf837098101a51bab186da. The application is recovered from canonical archive + ordered patches, not a replacement app. Patch `patches/chand-phase6-safeguards-20261226.patch`, SHA256 e2aeed45d287db25c21d0553f27c9bccadb2c96c05e35a7e214f17685a233c9c. Forward apply/check and reverse check passed; byte comparison of every changed path against isolated scoped baseline passed.
- Family grocery report: decimal-safe receipt totals with exact packed legacy reconstruction. Missing measured totals, invalid quantities, malformed currency and unsupported refunds fail closed; reconcile captured = net + refunded in integer paise. Duplicate provider capture claims in paid Grocery records excluded from spending, both retained for review; nonunique lookup index avoids destructive migration. Existing refund event and coupon audit remain independent; no new reward/coupon source assumptions.
- Documents: exact exceptional 15+ digit paise Excel text, normal paise numeric cells and literal user/catalogue labels; PDF formats integer paise. Empty/large/Hindi/Punjabi/invalid-character extraction tests. Existing export authorization and UI unchanged.
- Notices: entitlement rechecked inside notification transaction; conditional serial write makes revocation and delivery conflict safely. Retry/dedup privacy remains in-app only. No push provider, no token persistence or external delivery.
- Assistant: Unicode words including Devanagari/Gurmukhi combining marks intact, bounded public search; model response restricted to JSON containing existing product IDs, with invalid/unknown/duplicate IDs and extra fields rejected and timeout fallback. Grounded catalogue cards are rendered; optional model free prose is no longer surfaced, an intentional safety tradeoff. No hosted AI execution. Invalid/ambiguous quantities and budgets cause localized clarification rather than cart/list mutation; no new voice/camera/image path.
- Source-derived Mongo inventory now 86 (80 general + 6 Delivery Partner); added exact new nonunique index assertion. Initial full suite had four expected stale literal count failures (85 vs 86); updated assertions only after verifying actual index difference. Retain initial failure evidence.
- Existing app modes, layout, colors, navigation and original artwork preserved. No production dependency changes, live payment, or data deletion. Unsupported sources still unallocated or unavailable.
## Changed paths in recovered application
- `backend/chand_assistant_guard.py`
- `backend/chand_family.py`
- `backend/chand_family_accounting.py`
- `backend/chand_family_documents.py`
- `backend/chand_premium.py`
- `backend/server.py`
- `backend/tests/test_chand_assistant_runtime_synthetic.py`
- `backend/tests/test_chand_localization_contract.py`
- `backend/tests/test_chand_pending_safeguards.py`
- `backend/tests/test_chand_phase6_accounting_and_provider.py`
- `backend/tests/test_mongo_portability_tool.py`
- `frontend/app/chand.tsx`
- `frontend/scripts/test-chand-shopping.cjs`
- `frontend/src/lib/chand-shopping.ts`
## Actual rerun on final app
`real_runner_final.py` runs disposable Mongo primary and transaction verification, four prior fixture assertions newly executed, new accounting/catalogue fixture and Chromium with actual local API/DB. Each scenario exited 0; see `real-regression-final.log` and separate logs. The final source-derived index test assertion update did not affect runtime app. Browser Family flow actually passed create, invite/consent, list, login, budget, reports, QR, preferences, leave, closure. Web text-only smoke independently used intercepted synthetic API and actual exported bundle; no claim real hosted inference. Native remains NOT RUN.
Focused (Chand plus Mongo inventory) final fresh 112 passed, 20 warnings, 28.87s. Restricted broad backend final fresh 655 passed, 37 skipped, 27 warnings, 78.82s; 4 earlier failures fixed by explicit source-index inventory assertions; 4 unavailable preview/legacy live modules excluded, not passed. TypeScript, scoped ESLint, node shopping, node party planner and Expo Web export all exit 0; final browser smoke 0 page errors. See final logs.

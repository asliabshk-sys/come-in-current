# Phase 1 — read-only source reconciliation (25 December 2026 IST)
Starting remote work SHA: `7e675085360e9f90f74e65fd4845abde890be055`; local and origin matched, clean. Last recorded source change: `084824d` (refund-event reconciliation); `7e67508` records its evidence. Base archive SHA-256 `4cb8a397bee482b263e9b2f3ccf60d5818d20b42ecd60ef6c2bcc9fe6b041e33`, integrity checked. Replayed 42 coupon campaign patches and ten Chand patches in the sequence documented in RECOVERY.md; each passed apply checks; last patch reverse-check passed. No source changes in this phase. Tests from 3 December are historical, not newly executed.

| Workstream | Source state | Remaining verification / blocker |
|---|---|---|
| Offline Shop spending | Grocery report explicitly returns offline null; prior offline-source audit identifies no authoritative separate purchase/settlement ledger | Do not derive spending from directory/tracking records; owner/source-system contract and authenticated synthetic integration fixture needed |
| Product spending/refunds | Settled coupon snapshots and independent quantity/refund-event audit; unprovable credits unallocated | Defensive malformed evidence; other discount/reward allocation needs authoritative records; fresh current/prior consent regression |
| Family QR | Recipient/account-bound expiring digest; atomic joins and revocation; PNG | Fresh web/API checks, native deferred |
| PDF/XLSX | In-memory scoped report with three fonts and text shaping, literal spreadsheet text, revision checks | Fresh file integrity and privacy; renderer edge cases, native downloads deferred |
| Budget notices | In-app threshold worker, unique notices, transaction/retry | Fresh disposable DB regression; push provider and owner approval pending |
| Deletion | Reversible request, session invalidation, invitations/family transfer and closure | Fresh regression; legally approved final erasure/retention requirements absent |
| ₹99 membership | Historical sensitivity/workload evidence only; test entitlement | Verify actual costs and taxes before commercialization; owner approval |
| Original mascot | Original logo and mascot already integrated at 0f72f82, present in recovered frontend/assets/chand-ai | No replacement; verify actual hashes; earlier missing-art report superseded |
| Four-language AI | Four persisted locale choices, language mapping and local shopping parser | Check actual deterministic language coverage; hosted provider not executed |
| Native UI | Sixth tab and approved text shopping interface | Fresh web checks where possible; Android/iOS explicitly deferred |
| Shopping provider | Local catalogue/adapter, deterministic fallback, configurable assistant contract | Test local only; authorized hosted AI runtime/model and synthetic provider test needed |
| Billing/release | Test-only entitlement; production payment execution guarded/disabled | Real billing lifecycle, legal/commercial terms, deployment and external acceptance absent; NOT READY |

Original asset SHA-256:
- chand_ai_original_logo.png (192×192): c1ebb0a20df6326a4d93f520f897c7989505fc8c331e4660bf3f3ea1efe8cdb6
- chand_ai_mascot_icon.png (96×96): 4e9ffdfd9915c0c0df386bc8285348a07c1b97b82f5c6162fc9c14c40cf42b30

Evidence: previous [3 December report](../chand-family-remaining-work-20261203/REPORT.md), [artwork](../chand-original-artwork-20261202/REPORT.md), recovered backend/chand_family*.py, chand_premium.py, server.py and frontend/app/chand.tsx. Next: minimal safe local evidence validation, export hardening, privacy cache controls; no UI redesign, offline ledger invention, provider activation, real payment, legal decision or native test.

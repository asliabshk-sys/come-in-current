# Family Account remaining-work checkpoint

3 December 2026 (Asia/Kolkata). **PARTIALLY IMPLEMENTED.** Verified starting GitHub SHA `4645c267067ca418400070f46f1ac9d589964a61`. [Previous acceptance report](../chand-family-account-release-20261203/REPORT.md)

| Acceptance item | Status | Current evidence and remaining dependency |
| --- | --- | --- |
| Offline Shop Mode spending | BLOCKED | Audited current code, tracked evidence/patches and two source archives. The directory, onboarding and tracking contracts have no distinct purchase, settlement and refund ledger. The report still shows Unavailable. This audit did not query a production database. [Source audit](OFFLINE_SOURCE_AUDIT.md) |
| Product-level reports | PARTIALLY IMPLEMENTED | Each completed coupon refund must reconcile with its own quantity audit using cumulative paise rounding in recorded order. Credit differences cannot cancel each other across events. With unusable evidence, order net remains counted as Unallocated. Current and prior month and consent withdrawal passed via real API and disposable Mongo. Other discounts or refunds without authoritative line-level evidence remain Unallocated. [Integration test](refund_periods.py) · [Log](refund_periods.log) |
| QR invitations | WEB/API VERIFIED, NATIVE DEFERRED | Browser display, decoded token, recipient binding, expiry, revocation and replay verified. The Linux environment has neither Android tooling/device support nor iOS/Xcode. [API](qr-consent.log) · [Browser](browser.log) |
| PDF and Excel | VERIFIED ON WEB/API | Hindi, Punjabi and Latin extraction, paise values, prior figures, consent, authorization and both downloads passed. There are no renderer changes in this patch. [Focused test](focused.log) · [Browser](browser.log) |
| Budget notifications | IN-APP VERIFIED, PUSH AWAITING APPROVAL | The background trigger, opt-in, deduplication, rollback and retry passed. Expo, FCM and SNS comparison documents integration requirements. Official sources were inaccessible and no provider was selected. [Worker](deletion-worker.log) · [Rollback](notice-failure.log) · [Provider review](PROVIDER_AND_RETENTION_REVIEW.md) |
| Account deletion | REVERSIBLE REQUEST VERIFIED, FINAL ERASURE BLOCKED | Reverified two-session invalidation, reset cancellation, invitation revocation, ownership transfer, family closure and restricted retention of financial/audit data. Counsel must confirm applicable retention by record type, triggers and holds, field-level anonymization and the reviewer for irreversible execution. This checkpoint changes no deletion or authentication code. [Regression](deletion-worker.log) · [Retention review](PROVIDER_AND_RETENTION_REVIEW.md) |
| ₹99 and six-member costing | PARTIALLY IMPLEMENTED | Six-member local measurements and INR low/medium/high sensitivity remain documented. Added a comparison of what to procure for approved India-region rates and the costs that must enter the model. Provider site access was denied. No verified rate or commercial profitability claim. [Cost and source review](PROVIDER_AND_RETENTION_REVIEW.md) · [Network result](official-source-access.log) |

## Fresh verification

- Full backend regression **712 passed, 0 failed, 1 skipped**. Object storage was unavailable. [Log](full.log)
- Focused product accounting and multilingual export **2 passed**. These overlap the full suite. [Log](focused.log)
- TypeScript, scoped ESLint and Expo Web export exited zero. [Results](frontend.log) · [Browser build](export-browser.log)
- Disposable API/Mongo test verified 2,834 and 5,667 paise of product attribution in the current and previous periods respectively. Offsetting errors left 2,834 paise Unallocated, with consolidated spending unchanged. Product opt-out suppressed both periods’ rows. [Fixture](refund_periods.py)
- Chromium verified existing invitations, consent, both downloads, separate Cart, shared list, budget, closure confirmation and fresh personal sign-in. Mongo/API reverified notice failure recovery and retained account records. No native or production test took place. [Browser](browser.log) · [API/Mongo](deletion-worker.log)

## Replay and resume

Apply `patches/chand-family-refund-audit-reconciliation.patch` after `chand-premium-family-release-readiness.patch` in the recovered application. The patch changes only the Family refund reconciliation helper and the existing narrow regression test.

Full backend command is the same as the previous checkpoint with test-only API on port 8373 and a fresh disposable replica set database. The focused command is `python -m pytest -q -n 0 -ra --tb=short backend/tests/test_chand_family_finalization.py`. The new scenario expects the test-only API on port 8374, `comein_disposable_family_evidence_api` on port 27018, disposable admin environment variables and test Premium grants. Frontend commands are unchanged. Browser verification used API port 8375 and Web port 8376.

Resume from the verified remote evidence checkpoint. First obtain the authoritative Offline Shop ledger contract. Independently, obtain native test devices, verified India-region price documents or approved access to their official sites, an owner-approved push provider, and the counsel-approved retention/anonymization schedule before release of irreversible execution. Preserve the existing opt-in and keep the completion gate open.

Application patch commit `084824d17c7e290f94e70bcdf63a9b0ef79b73cb`. SHA-256 `a64a98c82f791aa35c71d65009cc1968e9c1be3d8189e12a4c25574b046efa84`. Forward and reverse apply checks passed. Final remote verification is in the delivery.

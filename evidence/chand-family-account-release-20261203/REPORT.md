# Family Account release readiness

3 December 2026 (Asia/Kolkata). **PARTIALLY IMPLEMENTED.** Baseline verified against GitHub `work` at `43b7032e34d25a5bcc1579fb17b817ccdb9db9c9`. The application patch is intended to follow `chand-premium-family-finalization.patch`. [Release patch](../../patches/chand-premium-family-release-readiness.patch) · [Previous acceptance report](../chand-family-account-finalization-20261203/REPORT.md)

| Criterion | Status | Result and remaining gate |
| --- | --- | --- |
| Offline Shop Mode spending | BLOCKED | The Shops directory and onboarding distinguish offline shops. The tracking API’s local-shop kind uses Grocery orders and no separate completed Offline Shop purchase, settlement and refund contract exists in the audited source. Owner confirmed no external contract was supplied. Report status remains Unavailable. |
| Product-level reports | PARTIALLY IMPLEMENTED | Consent, filter and prior-month rules remain in place. Immutable order coupon lines and fully reconciled, recorded refund allocations now feed the calculation. Refunds without matching per-line evidence remain in unallocated spending. Order-level rewards, old coupon snapshots without line allocations and unreviewed partial refunds remain unallocated. |
| QR invitations | VERIFIED ON WEB/API, NATIVE DEFERRED | Existing recipient-bound preview and redemption with expiry, revocation and replay protection preserved. Chromium rendered the QR and the final API decoder fixture validated the original opaque token. The environment has no Android emulator or iOS/Xcode device runtime. |
| PDF / Excel | VERIFIED ON WEB/API | Embedded Noto fonts and HarfBuzz preserve Hindi, Punjabi and Latin labels in PDF. Workbook continues to contain Unicode and numeric paise. Tests verify extracted mixed-script labels and amounts, and Chromium downloaded both formats. Native download remains outside available testing. |
| Budget notifications | PARTIALLY IMPLEMENTED | Current-month background scan uses the existing in-app notifications collection. Mongo rollback, retry, member opt-in, ownership and deduplication are verified. Owner withheld approval for device push. No push provider selected. |
| Account deletion | PARTIALLY IMPLEMENTED | Password-confirmed request, member departure, admin transfer or family closure, token/reset revocation, pending invite cancellation and authenticated deletion status are verified. Completed deletion, anonymization tools or retention periods require formal legal approval and operational review. |
| ₹99 and six-member costing | PARTIALLY IMPLEMENTED | India/INR six-person synthetic benchmarks and break-even sensitivity completed. Cloud egress denied official pricing pages. Production tiers, rates, paid billing economics and real support costs remain open. [Cost assessment](COST.md) |

## Implementation notes

- Product allocation reconciles signed-off coupon line snapshots to Grocery checkout and sums the approved refund quantity allocation across each completed provider refund. A missing or inconsistent audit leaves the entire remaining receipt amount unallocated. A fully refunded receipt contributes zero net spending. The API fixture attributes ₹56.67 on ₹85 captured after an audited ₹28.33 refund, then verifies the same amount stays unallocated without the line evidence. [Test](six_member_workload.py)
- The worker runs in the existing FastAPI startup/shutdown lifecycle. The default is a 60-second tick, configurable with `CHAND_FAMILY_NOTICE_INTERVAL_SECONDS` and disabled at zero. A database transaction serializes each notification with changes to family membership/preferences, and deterministic IDs prevent duplicates when multiple workers evaluate the same family. Report refresh remains available as a trigger. Existing per-member notice preferences and read APIs still apply.
- For account deletion, the request status and credential revocation commit together with Family disposition, invitation revocation and cancellation of password-reset credentials. Every previously issued JWT fails via the existing password-version check. On account deletion, a successful password check at a later login reports the retention-review status without issuing a token. Family-only closure revokes the requester’s sessions, leaves their independent account available at sign-in and leaves other members’ personal accounts and sessions alone.
- The request audit uses a new append-only `chand_family_deletion_requests` collection created on first request. Closed family snapshots and audited accounting records remain in restricted storage. No retention clock or irreversible erase job is set. Existing authorized financial-review roles are preserved. The new UI requires reauthentication and shows a confirmation before local sign-out. Browser initially exposed a receipt disappearing at logout, then verified the corrected receipt-first flow.
- This checkpoint adds no deployment, billing or production use. No environment access was inferred from application support for a provider.

## Executed checks

- Final full backend regression: **712 passed, 0 failed, 1 skipped**. Object storage is unavailable in the disposable test environment. [Log](full.log)
- Focused Chand, catalogue, UI contract, support and Mongo portability tests: **86 passed, 0 failed, 0 skipped**. These overlap the full suite. [Log](focused.log)

- The first full run on the complete workflow found a stale hardcoded collection count. The inventory check now explicitly requires the new deletion request collection and all 66 collections. [Initial full log](full-initial.log)
- The final bound-invitation fixture verified decoding, wrong-recipient access, expiry, revocation, replay, product and category consent, household reconciliation, and PDF/XLSX authorization. [Fixture](qr_and_consent.py) · [Log](qr-consent.log)
- TypeScript, scoped ESLint and Expo Web export exited zero. [Check results](frontend-final.log) · [Export](export-final.log)
- Chromium 390×844 passed invite/consent/list, independent Cart, both downloads, closure receipt, sign-out and fresh personal sign-in. [Fixture](browser-final.py) · [Log](browser-release.log)
- Disposable FastAPI/MongoDB validated real background notice evaluation without a report request, token and invitation revocation, record retention and both admin dispositions. [Fixture](deletion_and_worker.py) · [Log](deletion_and_worker.release.log)
- A forced pre-commit notice write failure returned 503, rolled back and delivered exactly once on retry. [Fixture](notice_failure.py) · [Log](notice_failure.release.log)
- The six-member case exercised 60/180/360 genuine test ledger entries over two simulated months and validated report amounts, prior totals, PDF sizes and the audited partial refund. [Log](six_member_workload.release.log)

### Reproduction

Apply `patches/chand-premium-family-release-readiness.patch` with `git apply`, after the prior Family finalization patch and from the separately recovered application root. The patch includes the font files and their SIL Open Font License. Install the existing Python test dependencies, including the catalogue test extras for `pypdf`, the updated Family report dependencies, and Playwright/Chromium for browser verification. Use the existing disposable local Mongo replica set at port 27018. API fixtures use `comein_disposable_family_completion_release_api` on port 8364 with `APP_ENV=test`, `CHAND_PREMIUM_TEST_GRANTS=1`, `CHAND_FAMILY_MEMBER_LIMIT=6`, and `CHAND_FAMILY_NOTICE_INTERVAL_SECONDS=1`. Seed disposable admin credentials via the existing test environment. For the browser, export Expo with `EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8364` and serve SPA fallback at port 8365. The bound-invitation and consent fixture uses database `comein_disposable_family_completion_acceptance_api` on port 8371 with limit 3 and the background evaluator disabled. The full regression uses a separate disposable database and the background fixture exercises worker timing separately.

```bash
mapfile -t suites < <(rg --files backend/tests | rg '/(test_.*|backend_test)\.py$' | rg -v '(test_preview_runtime_e2e|test_batch_5task_runtime)\.py$' | sort)
python -m pytest -q -n 0 -ra --tb=short backend/tests/test_preview_runtime_e2e.py backend/tests/test_batch_5task_runtime.py "${suites[@]}"
python -m pytest -q -n 0 -ra --tb=short backend/tests/test_chand*py backend/tests/test_catalogue_chand_adapter.py backend/tests/test_frontend_contracts.py backend/tests/test_task12_customer_support_contract.py backend/tests/test_mongo_portability_tool.py
python deletion_and_worker.py
python six_member_workload.py
PYTHONPATH=/path/to/recovered/backend python notice_failure.py
python qr_and_consent.py
python browser-final.py
cd frontend
./node_modules/.bin/tsc --noEmit
./node_modules/.bin/eslint src/components/ChandFamily.tsx src/lib/api.ts
EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8364 ./node_modules/.bin/expo export --platform web --output-dir /tmp/family-next/web-final
```

Resume once the Offline Shop Mode contract or an approved source decision is available. In parallel, validate native QR on actual supported runtimes, select a push provider only after owner approval, and finalize operational retention/anonymization with qualified legal review. Request production regional rate evidence and usage/support measurements before assessing ₹99 profitability.

## Git checkpoint

Application patch commit `4453e1e9da9c9b895d1b436e5de8be5c7b7b2c3b`. Patch SHA-256 `42d876cae45554d3601cc333cd80e56892544c50d2c3edb657757229e648e1e6`. Forward and reverse application checks passed. The enclosing evidence commit and remote SHA are in the delivery.

# Chand AI Family Account finalization

3 December 2026 (Asia/Kolkata). **PARTIALLY IMPLEMENTED.** Verified baseline `c00914a2828759da631dca5d1d27e1aa8f86aaa1` on `asliabshk-sys/come-in-current` branch `work`. The source changes are delivered as a replayable application patch, following this repository’s recovered-source convention. [Application patch](../../patches/chand-premium-family-finalization.patch)

| Item | Status | Evidence and remaining work |
| --- | --- | --- |
| Offline Shop Mode spending | BLOCKED | Directory and seller onboarding metadata describe offline shops. The local-shop tracking path reads the same Grocery order collection. No authoritative completed Offline Shop Mode source with distinct purchase identity, settlement and refund lifecycle was found. The API returns null and the UI/export display unavailable. |
| Product-level reports | PARTIALLY IMPLEMENTED | Exact reconciled product totals, category/product filtering, current/prior month, unallocated amount and independent prospective product consent work. Partial and full refunds reconcile against the top-level total. Line-level refund/discount allocation requires authoritative item evidence. |
| QR invitations | VERIFIED | Decoded PNG matches the existing recipient-bound opaque code byte for byte. The existing expiry, rejection, revocation and replay guards apply to both formats. Chromium displayed the QR and joined via the existing review flow. Native camera scanning remains pending. |
| PDF/Excel export | PARTIALLY IMPLEMENTED | Download and authorization verified in Web and API. Reports contain authorized member, category and product figures, reconciliation, prior month and budget. Excel retains Unicode and numeric paise. PDF uses a fallback label for non-Latin names until a suitable embedded font and shaping are tested. Native download was outside this verification. |
| Budget threshold notices | PARTIALLY IMPLEMENTED | Admin threshold, member opt-in, persisted in-app delivery, owner-only read, deterministic deduplication, refunds/recalculation and transaction rollback/retry verified. Current-month report refresh evaluates notices. Background triggering and push delivery require an existing supported integration or separate approval. |
| Account deletion | BLOCKED | No existing authoritative account deletion endpoint and retention workflow were found. Existing family leave, member removal and final close preserve private records. Full account deletion, invitation/session coordination and admin disposition require the account lifecycle and approved retention rules. |
| ₹99 membership costing | PARTIALLY IMPLEMENTED | Three scenarios, usage observations, fixed and variable formulas, break-even and existing limits documented. Monetary estimates and profitability require verified provider rates, billing tax/fees and production-like usage/support measurements. [Cost assessment](COST.md) |

## Accounting, privacy and rollback

A three-account fixture reconciled ₹150 supported spending, ₹130 after a ₹20 refund and ₹100 after consent withdrawal. A ₹60 full refund nets to zero. The previous month fixture was ₹70. The product fixture allocated ₹100 to grains before withdrawal. After the partial refund ₹30 remained unallocated, with the ₹130 total intact. The prior month, house totals and member totals are independent of the product row filters. Current members must still be authorized at read time. Withdrawing monthly consent withdraws category and product consent, and withdrawing category consent withdraws product consent. Export checks membership and the Family revision again before returning the file, uses private no-store headers and discloses no order, payment, private chat or profile records. Files downloaded while consent was valid cannot be recalled.

QR generation adds one local PNG to the invitation creation response. The encoded token carries no personal information, and acceptance still goes through authenticated recipient review. PDF and Excel render in memory. In-app notices omit spending totals and use the existing owned notification APIs. A pre-commit MongoDB failure returned 503, left no notification behind and recorded exactly one on retry.

Existing family and notification collections are reused. Optional product-consent and notice settings default to off. There is no database migration or backfill. The eight application files and dependency additions are listed in the patch. No new payment, checkout, navigation, Cart or unrelated mode changes were needed.

## Verification

- Full backend regression against final source, disposable MongoDB and local API: **710 passed, 0 failed, 1 skipped**. The skip is the existing object-storage test. [Log](full.log)
- Focused Chand, catalogue, frontend and support backend contracts: **72 passed, 0 failed, 0 skipped**. These overlap the full suite. [Log](focused.log)
- One scenario fixture passed across API and MongoDB, including invitation ownership/replay, shared-list concurrency, separate product consent, cross-family export isolation, refunds, decoded QR, downloadable PDF/XLSX, formula-looking text literalization, notice ownership, member removal and personal-record retention. [Fixture](integration.py) · [Log](integration.log)
- One in-process FastAPI scenario with real disposable MongoDB passed injected transaction failure, rollback and retry. [Fixture](notice_failure.py) · [Log](notice-failure.log)
- One Chromium 390×844 scenario passed, including invitations, QR display, consent, separate Cart, reload, budget settings and both downloads. The first run used an input-label locator for a QR exposed as an image. The role-based assertion passed on rerun. [Fixture](browser.py) · [Log](browser.log)
- TypeScript and scoped ESLint exited 0. Web export completed. No native or payment execution. [TypeScript and lint](frontend-results.log) · [Expo log](export.log)
- The first API fixture exposed category-filter shadowing. The final source passes the positive and negative filter assertions. No failures remain in the final executed runs.

## Reproduction

From the recovered application root, apply the included patch after `chand-premium-family-reporting.patch`. The patch passed forward checking against the previous source and reverse checking against the tested source. Install `backend/requirements-family-reports.txt` with the existing backend dependencies. The API fixture uses disposable replica set `127.0.0.1:27018`, database `comein_disposable_family_finalize` and test-only API `127.0.0.1:8350` with test entitlements enabled and member limit 3. Set the disposable `ADMIN_EMAIL` and `ADMIN_PASSWORD` in the environment. Install Python `pypdf`, `zxing-cpp`, and Playwright for the respective fixture. Use `PYTHONPATH=backend` plus the existing test dependency paths for the notice fixture. Serve the Expo export with its SPA fallback at port 8351 and Chromium at `/usr/bin/chromium`.

```bash
mapfile -t suites < <(rg --files backend/tests | rg '/(test_.*|backend_test)\.py$' | rg -v '(test_preview_runtime_e2e|test_batch_5task_runtime)\.py$' | sort)
python -m pytest -q -n 0 -ra --tb=short backend/tests/test_preview_runtime_e2e.py backend/tests/test_batch_5task_runtime.py "${suites[@]}"
python -m pytest -q -n 0 -ra --tb=short backend/tests/test_chand*py backend/tests/test_catalogue_chand_adapter.py backend/tests/test_frontend_contracts.py backend/tests/test_task12_customer_support_contract.py
python integration.py
PYTHONPATH=/path/to/recovered/backend python notice_failure.py
python browser.py
cd frontend
./node_modules/.bin/tsc --noEmit
./node_modules/.bin/eslint src/components/ChandFamily.tsx src/lib/api.ts
EXPO_PUBLIC_BACKEND_URL=http://127.0.0.1:8350 ./node_modules/.bin/expo export --platform web --output-dir /tmp/family-final/web
```

Resume at the authoritative Offline Shop Mode purchase contract and the approved account deletion and retention lifecycle. Obtain actual per-line evidence before attributing refunded or cart-discounted spending to products. Reuse existing consent and ownership guards, and keep the family completion gate open until the seven acceptance items are evidenced.

## Git checkpoint

Application patch commit `f212c32cd37b8cfc0b1c94bd48a024b1f368ec7d`. Patch SHA-256 `063935eb98a1f696ee89e882067acf2d38e56692ce2b7ca0130f311845d7ea44`. The containing evidence commit and branch verification are reported in the delivery.

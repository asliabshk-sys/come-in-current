# COME-IN Master Task Board

**Reconciled:** 22 November 2026 (Asia/Kolkata)
**Repository:** `asliabshk-sys/come-in-current` — `/workspace/come-in-current`
**Branch / final local verification baseline:** `work` / `e7d49ff4ce75fa8563e272657e4ac66c1fab8a69`
**Authority:** recovered original roadmap (`COME_IN_TASK_1_ORIGINAL_ROADMAP_RECOVERY.md`), existing master tracker, Task 1 evidence package, and owner-approval record.

## How to read this board

`COMPLETED` means retained implementation and supporting evidence exist. It is not a new runtime claim and it does not supersede an external validation gate. `VERIFIED` is used only where the cited evidence was independently checked for the current documented state. `REVIEW PENDING` requires an owner decision. `IN PROGRESS`, `BLOCKED`, `DEFERRED`, and `NOT STARTED` retain their ordinary meanings.

The recovered roadmap contains **22 canonical tasks**. Report labels such as Task 23–25 and Task 26–30 are later report/work labels, not extra canonical roadmap tasks; no new task order is inferred from them.

## Current control gate

| Gate | Status | Evidence / exact next action |
|---|---|---|
| Task 1 — Existing Project Audit | **APPROVED** | Owner approval recorded 22 November 2026 in `docs/TASK_1_OWNER_APPROVAL_RECORD_20261122.md`; final package manifest: 189/189 hashes verified. |
| Task 2 execution | **APPROVED** | Owner approved completed local scope on 22 November 2026; record: `docs/TASK_2_OWNER_APPROVAL_RECORD_20261122.md`. Deferred native/runtime testing remains visible. |
| Task 3 execution | **APPROVED / CLOSED** | Seller Dashboard final local package is in `evidence/task-3-seller-implementation-20261122/final-completion-20261122/`; 91 recovered-source contracts, TypeScript, targeted lint, web export, patch and archive checks passed. Owner approval is recorded in `docs/TASK_3_OWNER_APPROVAL_RECORD_20261123.md`. Task 4 requires separate authorization. |
| Phase 2 pre-launch business systems | **IN PROGRESS** | Authorized implementation began with the advertisement foundation in `evidence/phase-2-prelaunch-20261122/advertisement-foundation/`. It is not an owner approval or production-readiness claim. |
| Android / iOS native validation | **DEFERRED** | Separate authorized native/device phase required. |
| Razorpay TEST payment, webhook, refund | **DEFERRED** | Separate authorized provider phase with TEST credentials and webhook endpoint required. |
| Production configuration / infrastructure validation | **BLOCKED** | Requires approved non-production-equivalent deployment evidence and owner-controlled configuration; no production action is authorized. |

## Canonical task board

| ID | Canonical task | Original objective (condensed) | Reconciled status | Existing evidence / completed work | Pending, deferred, or dependency | Exact next action |
|---:|---|---|---|---|---|---|
| 1 | Existing Project Audit | Audit app, routes, workflows, API, DB, auth, gaps and duplicates before fixes. | **APPROVED** | Final owner package, security evidence, regression records; 189-entry final manifest verified; owner approval record saved. | External validation remains separate and does not affect this Task 1 governance decision. | Await separate authorization for Task 2. |
| 2 | Theme and Design | Consistent mobile design: yellow/forest-green/pale-mint, readable rounded cards and spacing. | **APPROVED** | Official icon configuration, static UI/theme audit, typecheck, lint, web export, static inventory and CHAND planner checks completed; no confirmed defect required a change. Owner approved local scope. | Native/device visual validation remains deferred to final project-wide testing. | Wait for separate owner authorization before Task 3. |
| 3 | Home Screen and Navigation | Clear access to online/offline shops, restaurants, Home Services and return paths. | **APPROVED / CLOSED** | Audit package plus recovered Seller Dashboard implementation/final local verification are saved; 91 contract tests and source/build checks passed. | Full device/runtime checks remain deferred; ads/membership/staff/branches/reviews/analytics require explicit policy decisions. | Task 3 owner approval recorded. Task 4 requires separate authorization. |
| 4 | Categories and Catalog | Grocery, essentials, local shops and restaurant catalog/menu. | **COMPLETED** | Historical catalog runtime evidence and source. | No fresh runtime run in this reconciliation. | Revisit only when catalog scope changes. |
| 5 | Quantity, Variants and Units | Size, weight, quantity, variants, unit pricing. | **COMPLETED** | Historical Mongo/transaction and measured-order evidence. | Low finding F-1: conflict loser response semantics; native/provider out of scope. | Triage F-1 only under an authorized defect task. |
| 6 | Search and Filters | Product/shop/restaurant search and relevant filters. | **COMPLETED** | Earlier reports and source retained. | Runtime recency not established. | Revalidate only on approved search/filter changes. |
| 7 | Cart and Checkout | Secure cart, price/stock revalidation, separate restaurant/grocery carts. | **COMPLETED** | Checkout/idempotency source and historical COD/pickup evidence. | Expo/device runtime deferred. | Revalidate on approved checkout change. |
| 8 | Repeat Order | Re-select old items with current stock and price checks. | **FULLY COMPLETED — Restaurant Mode** | Customer-owned delivered/picked-up history, exact option validation, current pricing, safe cart merge and verified checkout. Prior Task 24 Grocery evidence retained. | Native/device and genuine Razorpay TEST remain deferred. | See `evidence/task-8-restaurant-repeat-order-20261123/IMPLEMENTATION_REPORT.md`. |
| 9 | Out-of-Stock Replacement | Replacement and review. | **PARTIALLY VERIFIED** | [Evidence](../evidence/task-9-final/TASK-9-FINAL-COMPLETION-REPORT.md) | Financial execution and policy dependencies pending. | See final register. |
| 10 | Live Tracking | Truthful order tracking when backed by real data. | **COMPLETED** | Historical tracking endpoint E2E evidence. | No fresh runtime evidence. | Revalidate with a safe runtime environment when scope changes. |
| 11 | Order Help and Refund Status | Help, cancellation, refund status and shop-call assistance. | **IN PROGRESS** | Restaurant safeguards and grocery summary-state/offline coverage. | Provider-backed grocery refunds, notification/reconciliation and live role synchronization. | Schedule only after explicit provider-validation authorization. |
| 12 | Excel/CSV Price and Stock Import | Validated stable-ID price/stock import without duplicates. | **COMPLETED** | Import hardening and parser coverage retained. | Disposable-DB measured import apply evidence is historical/limited. | Revalidate when import flow is changed. |
| 13 | Login and Account | Secure account, profile and order history across modes. | **COMPLETED** | Historical auth/rate-limit evidence and Task 1 security corrections. | OTP is not part of current verified scope. | Revalidate upon any auth change. |
| 14 | Seller/Shop/Restaurant Panel | Manage products, prices, availability, menus and orders. | **COMPLETED** | Source and historical seller/restaurant evidence. | Fresh device/runtime test deferred. | Revalidate on approved panel change. |
| 15 | Admin Panel | Admin controls, management, announcements and RBAC. | **COMPLETED** | Historical UI/API/RBAC evidence. | Full current runtime test not established. | Revalidate on approved admin change. |
| 16 | Backend, Database and Security | Auth, authorization, validation, secrets, DB protection and recovery. | **IN PROGRESS** | SEC-01–SEC-09 local corrections and guarded test evidence. | SMTP delivery, restore drill, deployed CORS and external audit; OTP/session-management product decisions. | Address only under an approved security/reliability task. |
| 17 | Payments and Notifications | Secure payment and notification architecture. | **IN PROGRESS** | Local payment/webhook mocks and gated source controls. | Real Razorpay TEST flows, native sheets, provider refund lifecycle, push configuration. | Wait for separate TEST-provider authorization/resources. |
| 18 | Testing and Bug Fixes | Regression, bug reconciliation and release quality. | **IN PROGRESS** | Guarded local suites and Task 1 regression package. | External/runtime/native/provider coverage and future defect work. | Run focused tests only when an approved change warrants them. |
| 19 | Production Build and Launch | Production build/deployment/launch. | **BLOCKED** | No production action taken. | Owner approval, credentials, deployment plan, costs, production validation. | Do not start without separate authorization. |
| 20 | Smart Notification System | In-app and push notification behavior. | **IN PROGRESS** | In-app center/read state/role scope evidence retained. | Firebase/native configuration and real push delivery. | Await native/push authorization and configuration. |
| 21 | Smart Price Comparison | Comparison UI and data rules. | **IN PROGRESS** | Source/UI preserved. | Linked-master endpoint runtime and distance data evidence. | Define/authorize data source and runtime validation. |
| 22 | Home Services Logo/Icon and Tile Integration | Home Services visual tile and entry integration. | **COMPLETED** | Existing report and source/evidence retained. | No new work identified. | Revisit only if product direction changes. |

## Task 1 owner approval checklist — completed

- [x] Final evidence package exists at `evidence/phase-1-task-1-owner-review/completion-20261120T120143+0530/`.
- [x] `TASK_1_FINAL_MASTER_MANIFEST.json` records 189 entries; all were hash-verified in the saved review.
- [x] SEC-01–SEC-09 local source-level corrections and focused evidence are recorded.
- [x] Locally guarded backend/frontend/security evidence is preserved; the unscoped diagnostic with 17 environment errors is disclosed and excluded from guarded PASS totals.
- [x] Architecture, source archive and protected-file preservation evidence is recorded.
- [x] Owner accepted the historical and external-validation limitations.
- [x] Owner reviewed the seven intentional source/test changes listed in `TASK_1_CHANGED_FILES_AND_PATCHES.md`.
- [x] Owner explicitly approved Task 1 on 22 November 2026; see `TASK_1_OWNER_APPROVAL_RECORD_20261122.md`.
- [ ] Owner separately authorizes Task 2.

**Missing acceptance evidence (not a local failure):** native Android device/build validation; native iOS device/build validation; genuine Razorpay TEST payment, webhook and refund delivery; production infrastructure/configuration validation. These remain deferred or blocked and must never be reported as PASS without their own evidence.

## Prepared next task — do not start

**Canonical Task ID:** 2 — Theme and Design
**Status:** `NOT STARTED` for the next governed execution, notwithstanding retained historical implementation evidence.
**Dependency:** Task 1 owner approval is satisfied. Separate owner authorization to begin Task 2 is still required, along with a clean, verified `origin/work` checkpoint.

**Objective:** verify and, only if authorized by the Task 2 work order, make minimal changes necessary to maintain the existing yellow/forest-green/pale-mint, mobile-friendly visual system, readable cards/text, spacing and component consistency.

**Included:** source/evidence inventory of theme tokens/styles; approved visual consistency/accessibility defects; focused web/UI regression evidence; task-specific documentation and GitHub checkpoint.

**Excluded:** Home/navigation product redesign; Restaurant Mode behavior change; backend/API/auth/database change; Android/iOS device testing; Razorpay provider testing; production deployment; dependency/framework upgrades unless separately authorized.

**Acceptance criteria:** preserve existing UI decisions; record every changed visual file and before/after rationale; run focused checks for affected screens; avoid unsupported device claims; no regressions to customer, seller, admin, delivery, Restaurant Mode or CHAND surfaces; checkpoint is committed and remote-verified.

**Security requirements:** no secrets or `.env` files in Git; no production services/data; review uploads/URLs only if a Task 2 change touches them; do not weaken client-side protections to satisfy a visual test.

**Expected deliverables:** Task 2 scope/evidence report, change log, focused test logs, updated five checkpoints, updated handover, and a verified `origin/work` commit. A ready-to-copy execution prompt is in `docs/TASK_2_PREPARATION_PROMPT.md`.

## Permanent GitHub checkpoint protocol

After each meaningful work session: (1) update `COME_IN_LIVE_CHECKPOINT.md`; (2) update this master board/tracker; (3) update decisions, blockers and session log; (4) record completed/pending/deferred work; (5) record exact test evidence; (6) state the exact next resume point; (7) review every changed file; (8) exclude `.env`, credentials, keys, caches, dependencies and generated build output; (9) make a meaningful commit; (10) push to `origin/work` without force; (11) fetch `origin/work`; (12) verify local `HEAD == origin/work` with zero ahead/behind; and (13) verify a clean working tree. If any push fails, preserve the local checkpoint and report the failure and recovery command honestly.

## Reconciliation evidence and next action

This reconciliation performed no application test, source change, deployment, provider operation or Task 2 work. It fetched `origin/work` and verified local/remote equality at `0ecfbd08cc999d7106efbb0e28a6a9d3d56b114f` before documentation changes.

**Exact next action:** wait for the owner to separately authorize Task 2. When authorized, first fetch and verify `origin/work`, then begin only the prepared canonical Task 2 scope.

## Task 9 coupon checkpoint — 28 November 2026

Coupon Tasks 1 and 4 are **IMPLEMENTED – EXTERNAL VALIDATION PENDING**. Tasks 2 and 5 are **PARTIALLY COMPLETED**, with linked unpaid gateway orders requiring reliable terminal evidence and COD payout remaining pending independent execution evidence. Tasks 3 and 6 retain **COMPLETED & VERIFIED**. See the [coupon policy register](../evidence/task-9-final/coupon-six-tasks-20261128/POLICY-REGISTER.md).


## Chand Family Account finalization — 3 December 2026 (Asia/Kolkata)

Family Account is PARTIALLY IMPLEMENTED. The latest seven-item acceptance matrix records QR delivery, consented reports, exports and in-app notices plus the remaining financial, lifecycle and commercial gates. [Acceptance report](../evidence/chand-family-account-finalization-20261203/REPORT.md)


## Chand Family Account release readiness — 3 December 2026 (Asia/Kolkata)

Family Account remains PARTIALLY IMPLEMENTED. Latest acceptance matrix resolves the multilingual PDF gap and records remaining Offline Shop Mode, undocumented refund allocations, native QR, push approval, final retention/legal review and pricing gates. [Acceptance report](../evidence/chand-family-account-release-20261203/REPORT.md)


## Chand Family Account remaining work — 3 December 2026 (Asia/Kolkata)

Family Account remains PARTIALLY IMPLEMENTED. Verified per-refund line attribution. Offline, native QR, push, final erasure and production-rate gates are recorded in the current report. [Acceptance report](../evidence/chand-family-remaining-work-20261203/REPORT.md)

## CHAND pending-work Phase 1 — 25 December 2026 IST

Current starting source 7e675085360e9f90f74e65fd4845abde890be055 recovered and audited; no app source change. Original artwork is present; Family and CHAND remain PARTIALLY IMPLEMENTED; production NOT READY. Continue from the audit/recovery in evidence/chand-pending-completion-20261225/PHASE1_AUDIT.md and RECOVERY.md. Old tests are historical. Owner has authorized only safe local fixes, tests and work-branch checkpoints; native, live payment, external provider activation and legal/irreversible actions remain blocked.

## CHAND Phase 2 — safe local safeguards, 25 December 2026 IST

Apply patches/chand-pending-local-safeguards-20261225.patch LAST. Seven scoped files changed; exact patch replay verified. Focused fresh regression 73 passed; deterministic shopping and party planner passed. API fixture uses mocked DB/transactions, not real Mongo. See evidence/chand-pending-completion-20261225/PHASE2_IMPLEMENTATION.md. Family and CHAND partial; production NOT READY. No native/hosted/real payment/legal approval. Continue remaining regression and external acceptance planning.

## CHAND Phase 3 — 25 December 2026 IST

Apply patches/chand-pending-assistant-regression-20261225.patch after Phase 2. Four actual assistant endpoint cases passed with mock DB/provider; hosted validation NOT RUN. Full backend attempt 628 passed, 37 skipped, 8 collection errors; explicitly restricted offline rerun 628 passed, 37 skipped. TypeScript, corrected scoped lint, Expo Web export passed; browser launch/download and replica-set start blocked. See evidence/chand-pending-completion-20261225/PHASE3_REGRESSION.md. Final regression includes four added tests; no production readiness claim.

## CHAND Phase 4 — 25 December 2026 IST

Acceptance plans saved in evidence/chand-pending-completion-20261225/PHASE4_EXTERNAL_ACCEPTANCE.md: offline ledger, refund evidence, Android/iOS and Web, export, provider-neutral push registration/revocation, fail-closed retention design, transparent INR costing, branding, four-language AI/provider, billing/release. Documentation only; none of these external approvals/tests were executed. Production NOT READY; no provider chosen and no legal duration or commercial price finalized.

## CHAND Phase 5 — final local checkpoint, 25 December 2026 IST

Final report: evidence/chand-pending-completion-20261225/FINAL_STATUS.md; recovery order: RECOVERY.md in same evidence directory. Final fresh focused 77 PASS, widened offline 632 PASS/37 SKIP; full earlier attempt 8 collection errors; no actual DB replica-set/browser/native/hosted/real billing PASS. Application patches: chand-pending-local-safeguards-20261225.patch then chand-pending-assistant-regression-20261225.patch, exact replay/hash verified. Phase 4 parent 2495318944cf27ea469ecb4aaee1634390581b51; final checkpoint is this evidence commit on work. CHAND and Family PARTIALLY IMPLEMENTED, production NOT READY. Stop before owner/legal/provider/native/billing/irreversible gates; resume only with a disposable real DB/browser and the explicit acceptance plan.

## CHAND Phase 6A/B — 26 December 2026 IST

Starting remote/local/origin HEAD a2ee0a5a0b4ee34766de050624a6bf19ad434a7f verified. New actual disposable MongoDB 7.0.45 replica set primary, commit/rollback, four live API scenarios PASS; Chromium 158 browser smoke with synthetic API, TypeScript/scoped ESLint/Expo Web build PASS. See evidence/chand-phase6-20261226/PHASE6A_B_ENVIRONMENT_AND_REAL_REGRESSION.md. No app source changes, native, vendor or billing tests. All overall external gates remain open. Continue accounting safeguards and phase 6 tests.

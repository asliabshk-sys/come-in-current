# Chand AI Family Account reporting continuation — 3 December 2026

**PARTIALLY IMPLEMENTED.** This checkpoint extends the verified family membership, invitations, consent, list and budget from `4e8f302f3aef936e83eac91c3e93b8e497941a38`. [Original acceptance report](../chand-family-account-implementation-20261202/REPORT.md)

## Additions and customer data protection

- Members can separately opt into aggregate category sharing after consenting to share monthly totals. Existing and new accounts start with category sharing disabled. Category reporting starts at the separate consent timestamp. Withdrawing monthly sharing also withdraws category sharing. No member-level category details, product names, order IDs or payment credentials are added to the public report.
- Category amounts use stored order line category and amount information, with exact reconciliation to settled spending after accounting for delivery. Refunded orders, coupon/reward adjustments and incomplete line metadata stay outside category attribution. The report shows the difference as unallocated spending so the sum remains auditable.
- The report displays reconciled refunds and previous-month eligible spending when records exist. Comparison uses the current consenting membership and each person's consent window. Withdrawn or departed members stop contributing to new reads.
- A supported-spending budget warning appears in the report when the total exceeds the target. Background or push notifications are not implemented.
- The existing revision guard rejects a report if membership or consent changed while it was being generated. No new Mongo collection, migration, role or external service was required. Individual budgets, order/Cart rules, payments, navigation, theme and artwork are untouched.

## Reconciliation and tests

The disposable API fixture rechecked three isolated accounts, bound invitations, concurrent edits, owned chat and order data, member removal, leave and consent withdrawal. The family total moved from ₹150 to ₹130 after a ₹20 partial refund and to ₹100 after withdrawal. A fully refunded ₹60 order contributed ₹0 net and its refund was shown in the aggregate. Category opt-in recorded ₹100 for grains and initially left ₹50 unallocated. After the partial refund it left ₹30 unallocated. Turning off category sharing removed the category breakdown while preserving the authorized ₹130 total. A previous month fixture contributed ₹70 and did not change the current month. A ₹120 target triggered the live over-budget warning. [API/Mongo fixture](integration.py) · [Result and local timings](integration.log)

- Full final backend regression: 710 passed, zero failed, one skipped because object storage was unavailable. [Backend log](full.log)
- Focused Chand, frontend, support and portability regression: 79 passed.
- TypeScript, targeted ESLint and Expo web export passed.
- Disposable Chromium verify result: passed invitation, category opt-in and withdrawal, shared list, budget, fresh-login persistence, empty Cart and leave. [Browser fixture](browser.py) · [Browser log](browser.log)
- No production records, native device testing or payments were used.

## Remaining gaps

Offline Shop Mode does not have an identified authoritative completed-purchase source in the audited implementation. The report field continues to indicate unavailable. Product-level sharing, PDF/Excel exports, QR invitations, threshold notification delivery and account-deletion interaction are not implemented or verified. Category reporting deliberately leaves unsupported amounts unallocated. The cost fixture measures a local report and one list operation, with no production load or six-member subscription cost claim.

The [application patch](../../patches/chand-premium-family-reporting.patch) follows the original Family Account patch. Modified application files are `backend/chand_family.py`, `backend/chand_premium.py`, `backend/server.py` and `frontend/src/components/ChandFamily.tsx`.

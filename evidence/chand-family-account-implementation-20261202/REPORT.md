# Chand AI Premium Family Account — 2 December 2026

**PARTIALLY IMPLEMENTED.** Voluntary membership, bound code invitations, consent, scoped spending and budget, and the shared list function in the disposable account journey. A complete category/product accounting breakdown, Offline Shop Mode accounting and notifications are unresolved.

| Workstream | Status | Evidence and limits |
| --- | --- | --- |
| Membership and entitlement | COMPLETED AND FUNCTIONALLY VERIFIED | Active Premium customer can create or join one active family. A Mongo unique partial multikey index rejects duplicate memberships across families. A family snapshot retains the configured cap (default six including admin). Three-account and fresh-browser-login tests passed. |
| Code invitations | COMPLETED AND FUNCTIONALLY VERIFIED | Random single-use codes, hashed server storage, 24-hour expiry, recipient binding to an account present at issuance and its email, preview, explicit join/reject and admin revocation. Wrong-recipient, expired, revoked, replayed and concurrent acceptance tested. No QR support was added. |
| Consent and isolation | COMPLETED AND FUNCTIONALLY VERIFIED | Sharing is off by default. A member may join without sharing, explicitly opt in, withdraw and leave. The report only reads supported purchases from the latest consent start. Family APIs expose pseudonymous member references and aggregates. Existing order and chat data remain owner protected and preserved. |
| Reporting | PARTIALLY IMPLEMENTED | Existing settled-delivered Grocery evidence rules power household and member totals. Verified COD and linked Razorpay captures count on the existing India payment-month basis. Reconciled provider refunds reduce spend, cancelled and failed payments are excluded. Offline source is marked unavailable, and product/category totals, split, trend comparisons and PDF/Excel exports are pending. |
| Shared list | COMPLETED AND FUNCTIONALLY VERIFIED | Add, edit, delete, private participation setting, admin global list setting, collaborator markers, version conflicts and separate Cart verified. A write from another family cannot address the item. |
| Administration | COMPLETED AND FUNCTIONALLY VERIFIED | Admin invitations, withdrawal, removal and list controls use stored roles. Admin cannot leave while other members remain. They can remove members and then close the family. Last 1,000 audit entries remain internal. |
| Family budget | PARTIALLY IMPLEMENTED | Admin can set a per-month target and authorized members can view remaining supported spend. Browser change and API refund/consent recalculation verified. Notifications and category or historical breakdowns are pending. |

## Reconciliation, privacy and operation

The API fixture recorded three distinct account memberships. The two consenting people contributed ₹100 and ₹50, so the supported total was ₹150. A reconciled ₹20 partial refund reduced it to ₹130, and withdrawal removed that member's remaining ₹30 for a total of ₹100. A failed payment, cancelled order, fully refunded payment and the non-consenting member's purchase did not increase the total. Purchase records and private conversation remained after withdrawal and leaving. Direct cross-user chat, order details and tracking access were rejected, and the report included no payment identifier or personal account ID.

Active Premium access gates every read, report and grant of power. Authenticated withdrawal and leaving remain available after expiry to protect member control. No family controls change personal account identity, personal budget, private list, Cart or orders. The complete account-deletion interaction is untested because no existing account-deletion route was found. No history is copied into a family document. Historical report reads calculate from current consent and membership. Previously delivered reports cannot be recalled.

All list and membership updates compare revisions. Two concurrent edits based on the same revision yielded one successful write and one conflict. Browser tested account creation, invitation preview, join without sharing, opt-in, list writing, fresh-login persistence, budget, empty Cart, withdrawal and leave. The first API harness used an invalid negative revision for the foreign-family edit, triggering input validation. The corrected fixture uses the foreign family's own valid revision and verifies that the item is inaccessible.

## Source and regression

One additive Mongo collection with a unique active membership index and a sparse invitation digest index. Existing document models are unaffected. The shared accounting helper preserves existing individual budget semantics. The Mongo portability scanner and exact inventory tests include the new modular collection and startup indexes.

Implementation files: `backend/chand_family.py`, `backend/chand_premium.py`, `backend/server.py`, `frontend/src/components/ChandFamily.tsx`, `frontend/app/chand.tsx`, `scripts/mongo/comein_mongo.py` and `backend/tests/test_mongo_portability_tool.py`. Apply [the source patch](../../patches/chand-premium-family-account.patch) after the Premium history and budget checkpoint.

- Full backend regression: 710 passed, zero failed, one skipped for unavailable object storage. [Backend log](full-final.log)
- Focused Chand, frontend, support and Mongo portability regression: 79 passed.
- TypeScript, targeted ESLint, deterministic shopping and 11 party-planner assertions passed. Expo web export passed.
- [Browser workflow](browser.py) · [Browser result](browser-final.log)
- [Disposable API/Mongo fixture](integration.py) · [API result](integration-final.log)
- No production data, real payments or native devices were used.

## Performance and cost

The local fixture reports the measured wall-clock time of one three-member report, one shared-list write, and the BSON size of its populated document in the API result. These are loopback observations, with no load, notification or storage replication overhead. Family reports reuse the bounded per-person accounting scans. There is no verified six-person production cost estimate or ₹99 profitability conclusion. A production cost study still needs observed member counts, monthly order distributions, database load and metered notifications.

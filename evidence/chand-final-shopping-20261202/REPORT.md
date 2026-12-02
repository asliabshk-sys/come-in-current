# Chand AI final shopping phase — 2 December 2026

**PARTIALLY COMPLETED.** The signed-in shopping journey works through explicit Cart confirmation, including list recovery and approval of a revalidated catalogue alternative. Direct customer initiation of a placed-order replacement remains blocked by the existing staff authorization policy. Live shop confirmation needs an authorized operator with genuine evidence.

## Workstreams

| Workstream | Previous state | Implemented and tested | Remaining |
| --- | --- | --- | --- |
| Smart Text Shopping | Bounded pantry commands and manually saved lists | Single-shop multi-item additions, duplicate prevention, target quantity corrections, references to the last selected list item, clarification for broad grocery requests, and authenticated local recovery of list, budget and selected listing. Existing live conversation and oil follow-up remain available. Browser verified mixed Hindi/English additions, correction, page reload, reference and a fresh customer's empty list. | General-purpose multi-turn reasoning remains bounded. Local recovery is device-local. The complete transcript and unconfirmed actions are not persisted. |
| Product search and alternatives | Exact pantry and catalogue matching, shallow pack suggestions | Exact aliases take priority, with single-edit ASCII pantry candidates offered for review. Alternatives use the current catalogue, matching pantry family, category and compatible measurement basis. Same-amount prices and different-pack unit prices are labelled separately. Before replacement the selected offer is reloaded and checked for price, stock and quantity changes. Browser verified decline and approval; deterministic tests covered fuzzy candidates, quantity and price arithmetic. | Broad typo correction and arbitrary catalogue equivalence remain outside the conservative matcher. Alternative selection needs actual pack or measured metadata. |
| Stock and price verification | Owned Assist history and evidence fields, evidence could be overwritten | Existing Assist lifecycle provides pending, awaiting and closed labels. Authorized operators can post verified available, verified unavailable, changed price or failed evidence. Terminal evidence is protected atomically. Failed checks can be retried while open. Customer history exposes public outcome and price difference. The Cart confirmation endpoint resolves current prices and blocks mismatched confirmed prices or recorded unavailability for the same selection. Disposable API tests verified authentication, ownership, terminal rejection, failed retry and price/stock gates. | Genuine shop responses require the operator workflow. No approved expiry duration was located. Catalogue is revalidated, and conflicting shop evidence requires a new check; no automatic age limit is assumed. |
| Shop assistance and order replacement | Authenticated orders and support, separate existing replacement screens | Chand links an owned order to its existing Grocery or Restaurant offer review. For a pre-order list item it can find current alternatives and replace only that line upon explicit approval and revalidation. Browser verified unavailable detection and keeping or replacing the original line. Existing server replacement regression runs are included in the full suite. | Existing initiation endpoints accept shop staff/admin only. Chand does not initiate a placed-order case as a customer. The existing support handoff and seller-issued offer are required. The native/device flow is outside scope. |

## Integrated journey

A disposable Chromium run asked for groceries in Hindi, received a clarification, chose a shop and added sugar, salt and oil across turns. It changed salt quantity, reloaded the persisted list, corrected the same item by reference, and compared real fixture shops without delivery pricing in the ranking. After the selected sugar listing went out of stock, the customer declined the alternatives once, then selected a two-pack equivalent with a ₹2.00 difference. Oil and salt remained in the list. Cart stayed empty until a separate confirmation validated by the server. A second customer saw a fresh list. The order replacement link reuses the existing offer screen and lifecycle. The journey used no real order.

## Security and interfaces

`POST /assistant/cart-confirmation` requires an authenticated user. It reuses Grocery line validation, verifies the submitted item subtotal, checks the owner's matching Assist evidence and records a short-lived confirmation in the existing Grocery quote collection. A `chand_cart_confirmed` record cannot be submitted as a checkout quote. The existing Cart remains a device-local store, and the server record gates Chand's transfer; it does not create a server-owned synchronized Cart. Checkout still validates the complete Cart. Signed-out Chand users can browse and use an in-session list and must sign in for the verified Cart transfer.

The existing Assist history includes the customer's selection metadata and public evidence; private operator references remain in the admin record. No new collection, migration, delivery fee policy or role was added. No production orders, payments, shop contact or native device tests were performed.

Application files modified: `frontend/app/chand.tsx`, `frontend/src/lib/chand-shopping.ts`, `frontend/scripts/test-chand-shopping.cjs`, and `backend/server.py`. The repo's [continuation patch](../../patches/chand-ai-final-shopping.patch) follows the advanced shopping patch. The original artwork and unrelated screens are outside the patch. Browser and API fixtures are documented with the evidence.

## Fresh results

- TypeScript and scoped ESLint passed. Deterministic shopping checks and the 11 existing party-planner assertions passed.
- 67 focused Chand, frontend and support contracts passed.
- Expo web export passed. [Browser log](browser.log)
- Disposable API fixture passed for Assist customer isolation, operator authorization, terminal transitions, server Cart confirmation, checkout selection and separate delivery/pickup amounts. [API fixture](integration.py)
- Backend full suite: 710 passed, zero failed, one skipped for unavailable object storage. [Backend log](full-backend.log)

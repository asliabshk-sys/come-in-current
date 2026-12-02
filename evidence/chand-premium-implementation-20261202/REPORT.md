# Chand AI Premium acceptance — 2 December 2026

The project remains incomplete. This checkpoint adds a test-gated entitlement foundation, opt-in private conversation snapshots, and an individual budget with a labelled subtotal for supported Grocery purchases. The existing Free Chand screen, Cart, payment flows, routes and artwork remain available. No charge or production entitlement was created.

## Feature-by-feature gates

| Feature | Frontend | Backend and persistence | Customer journey and data | Positive, negative and privacy evidence | Status |
| --- | --- | --- | --- | --- | --- |
| Subscription and entitlement | Access display | Server checks and atomic test-grant history | Test grant, use, pending/expired/cancelled denial verified | Direct unauthenticated/free/inactive access denied; customer cannot grant | PARTIALLY IMPLEMENTED |
| Private chat history | Save, list, reopen or delete | Owner-scoped Mongo snapshots with optimistic revision | Fresh browser authentication reopened saved messages and list; deletion verified | Cross-user read/delete rejected; concurrent saves yield one success and one conflict; owner deletion after expiry | COMPLETED AND FUNCTIONALLY VERIFIED |
| Monthly Grocery account | Labelled supported subtotal in budget | Reads matched delivered COD collection and linked Razorpay capture plus reconciled refunds | ₹100 cash plus ₹50 capture minus ₹20 partial refund produced ₹130; cancelled and prior-month fixtures excluded | Month boundary and customer ownership tested | PARTIALLY IMPLEMENTED |
| Family account | Absent | Absent | Not run | Not run | NOT IMPLEMENTED |
| Individual and family budget | Individual month and target form | Private individual target; scoped Grocery subtotal | Save and fresh-session reload verified; ₹250 − ₹130 = ₹120 in API fixture | Invalid month and cross-user isolation tested | PARTIALLY IMPLEMENTED |
| Photo Shopping | Premium upload UI absent | Existing Free vision adapter inspected | Genuine identification and verified product selection not tested | Provider capability not established in this environment | BLOCKED BY EXTERNAL DEPENDENCY |
| Verified price alerts | Absent | Absent | No notification fixture or background trigger | Not run | NOT IMPLEMENTED |
| Consumption predictor | Absent | Absent | No verified prediction dataset | Not run | NOT IMPLEMENTED |
| Personalised offers | Absent | Absent | No consent-aware offer recommendation added | Not run | NOT IMPLEMENTED |
| Advanced shopping | Existing Free flow reused from the screen | Existing catalogue and confirmation APIs | Regression helper tests plus browser list recovery; no new comprehensive Premium multilingual journey | Existing regressions below | PARTIALLY IMPLEMENTED |
| Shop assistance and replacement | Existing Free flow retained | Existing owned orders and staff-gated replacement | No new Premium request workflow | Existing backend regression only | NOT IMPLEMENTED |
| Premium UI | History and individual budget shown when the server reports active access | Backend still checks each request | Browser save, budget, reopen and deletion verified | Other modules have no visible controls | PARTIALLY IMPLEMENTED |
| Security and performance | Account-specific Chand workspace | Ownership and entitlement enforced; local timings only | Partial | Entitlement, revision conflict, ownership and deletion verified; family/image/load review pending | PARTIALLY IMPLEMENTED |

## Behaviour and boundaries

- Subscription price and duration are configurable with `CHAND_PREMIUM_PRICE_PAISE` and `CHAND_PREMIUM_DURATION_DAYS`. Defaults are 9,900 paise and 30 days. Grant changes require an authenticated admin, `APP_ENV=test` and `CHAND_PREMIUM_TEST_GRANTS=1`. Production billing, customer cancellation, automatic renewal and commercial approval remain pending.
- A saved conversation is an explicit copy of up to 50 messages and 40 shop listing references. Reopening re-resolves the list from the current catalogue. Missing saved items produce an error while preserving the current list and saved copy. Records support owner deletion including after expiry by API. No automatic retention expiry or cross-device background save is provided.
- Budget accounting uses India month boundaries and payment/collection time. Coverage is limited to delivered Grocery orders with verified cash collection or linked INR payment evidence. COD refund/adjustment records, unresolved payment evidence, cancellations and unsupported payment methods are excluded. No offline provenance, category split, order history, PDF/Excel, family aggregation, forecasting, or alert delivery is claimed.
- Family, price monitoring, prediction, consent-aware offers and a Premium replacement request require additional implementation. They have not been delivered in this checkpoint. The existing Free support and replacement authorizations remain intact.
- Scope adds three collections on demand and one conversation listing index. The existing Mongo portability tooling and exact inventory assertions were updated. No migration, new dependency, production payment or native device test was run.

## Checks executed

- First full regression exposed five inventory assertions after adding a startup index. The collection scanner now includes the modular Premium collections and the inventory tests assert the new index and all three collections. [Initial full log](full-first.log)
- Final backend regression: 710 passed, zero failed, one skipped for unavailable object storage. [Final backend log](full-final.log)
- The focused Mongo portability suite passed all 12 tests.
- TypeScript, targeted ESLint, deterministic shopping and the 11 existing party-planner assertions passed.
- Expo web export and a 390×844 Chromium workflow passed. The flow saved chat and list, set a monthly budget, authenticated in a fresh browser context, restored chat and list, reloaded the target and explicitly deleted the saved chat. [Browser fixture](browser.py) · [Browser log](browser.log)
- A disposable API and Mongo test checked access controls, cross-user deletion, optimistic concurrent updates, physical deletion, budget ownership, month boundary, verified COD, cancellation exclusion and partial refund arithmetic. [Integration fixture](integration.py)
- A second disposable server with the grant flag unset returned 404 for the grant endpoint even to a signed-in admin.
- No native device, payment-provider, genuine vision or family-isolation tests were run.

## Cost evidence

On the disposable loopback server, 20 serial requests per endpoint had medians of 3.72 ms for entitlement, 4.16 ms for empty history and 5.12 ms for an empty budget month. These are local latency samples without concurrency. Two local BSON samples used 4,139 bytes for eight short Hindi turns and 752,007 bytes for 50 turns with 5,000 Hindi characters each, excluding index, replication and backup overhead. The budget read evaluates at most 500 candidate orders and rejects an oversized month; higher volumes need pagination or an accounting projection.

Metered token/image usage, vision, reports, notifications, polling costs, production storage, subscriber usage mix and six-member family cost are unmeasured. ₹99/month profitability cannot be determined.

The [source patch](../../patches/chand-premium-private-history-and-budget.patch) follows the final shopping patch from the prior checkpoint.

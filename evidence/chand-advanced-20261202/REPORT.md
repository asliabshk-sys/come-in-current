# Chand AI advanced shopping checkpoint — 2 December 2026

**PARTIALLY COMPLETED.** The implementation uses the existing catalogue, Cart, quote, order-support and Assist services. Live shop confirmation depends on an authorized operator obtaining actual evidence. The disposable tests verify recording and display of evidence states.

## Task status and original inventory

| Task | What existed | What this checkpoint implements and verifies |
| --- | --- | --- |
| 1. Existing audit | Expo Router has a direct Chand route and a tab wrapper. FastAPI offers public assistant context, approved-shop catalogue, authenticated order support and an Assist creation/status workflow. MongoDB already stores products, shops and Assist requests. The screen already rendered chat, logo and mascot, shopping lists, party planning and support. | Verified the checkout, source checkpoint, existing assets, app state, API and test contracts before implementing. Found direct purchase controls in the assistant's shared product cards, no equivalent SKU ranking and no customer Assist history or structured shop evidence. |
| 2. Advanced UI | Text-only chat, error/retry, loading, options and localized composer existed. | Added status, welcome suggestions, shopping and comparison cards and Assist status. Verified logo, comparison, composer and mobile Chromium layouts. A native keyboard/device pass was outside scope. Image shopping stays hidden because the configured environment has no supported vision provider. |
| 3. Smart text | Existing optional provider and public catalogue fallback. | Verified Hindi/Hinglish/English pantry intents, units, pack count, budget, list actions, remembered oil clarification and basic comparison follow-up. Parser coverage is bounded to the listed pantry aliases and exact catalogue names for comparison. Arbitrary multi-turn language understanding remains partial. |
| 4. Product search and budget | Public catalogue access and an editable plan existed. | Uses approved-shop catalogue data. Applies stock, quantity, pack and available variant criteria. Prefers a recognized brand for single-item queries. Builds a complete single-shop budget proposal when available and shows an over-budget subtotal or alternatives. Mixed-shop proposals, broader fuzzy recognition and price-delta labeling for every alternative remain partial. |
| 5. Shopping list and Cart | List persistence, quantity controls and catalogue refresh existed. | Added text edits and concrete offer selection, removed direct purchase controls from Chand cards, added same-shop and aggregate quantity checks, account/list-change guards, and explicit reconfirmation after price changes. Verified budget list, text removal, selected non-lowest shop and Cart state in Chromium. |
| 6. Verification | Assist accepted requests and supported generic admin status. | Adds optional listing/quantity metadata with existing checkout pricing validation, customer-owned status history and admin-only evidence for verified, changed price, unavailable or failed. Unanswered requests show no shop confirmation. Verified authorization, client price mismatch and state transitions in disposable API checks. Live operator and shop response are external. No staff dashboard UI was changed. |
| 7. Cheapest Shop Finder | No dedicated comparison. | Uses conservative exact groups and sorts by item subtotal. Verified ties, availability, missing data, size and variant boundaries, and a non-lowest shop moving into Cart. Unit-price comparisons across different pack sizes are outside this checkpoint. |
| 8. Shopping assistance | Existing authenticated Grocery and Restaurant support, order/refund status and customer-approved replacement flows. | Routes order-status text to owned orders and shows alternatives if exact quantity/pack is unavailable. Reuses Assist from a selected list line. AI-driven replacement execution and comparative price deltas for out-of-stock alternatives remain partial. Existing order replacement screens and their confirmation flow are intact. |
| 9. Verification and checkpoint | Existing contract, integration and full backend suite. | Added deterministic shopping tests and local API and Chromium verification. Final results are below. |

## Matching and checkout

Groups require an exact normalized listing name, known brand, comparable pack size or measured sale basis, equivalent named variant, and the same quantity. Groups need at least two real shop listings after stock and price filtering. Equal-price shops are all labelled lowest. Unknown pack or brand data stays in ordinary listings. A selected offer carries the existing product ID and variant ID into the list. Before Cart mutation Chand refreshes listing prices and stock and validates the combined quantity. The existing checkout accepts one shop and calculates delivery or pickup independently. A local API fixture verified ₹29 delivery and ₹0 pickup for the selected non-lowest listing without creating an order. The ranker test also varied delivery charges and still selected the lowest item subtotal.

## Source and interfaces

Modified application source: `frontend/app/chand.tsx` and `backend/server.py`. Created `frontend/src/lib/chand-shopping.ts` and `frontend/scripts/test-chand-shopping.cjs`. Updated `backend/tests/test_chand_feedback_contract.py` and `backend/tests/test_chand_shopping_integration_contract.py` for aggregate quantity and the selection-only cards. The repository's [continuation patch](../../patches/chand-ai-advanced-shopping.patch) applies after the original artwork patch.

The existing Assist POST accepts optional `shopping_item` metadata. Using it requires authentication and existing quote validation. The previous request shape remains compatible. Added customer-scoped `GET /requests/assist/mine` and admin-scoped `PATCH /admin/requests/assist/{id}/shop-verification`. Optional fields are stored in the existing `agent_assist` collection with audit history. No migration or new collection. Genuine shop confirmation requires an authorized operator with evidence. Generic completed status never implies confirmed stock or price. The existing seller dashboard, theme, navigation, checkout and payment flows were preserved. Original logo and mascot files matched their previous bytes.

## Fresh verification

- TypeScript and targeted ESLint passed.
- 67 focused Chand, support and frontend contracts passed. The first run surfaced two legacy assertions for the old Cart quantity and shared purchase cards. Those expectations were updated to cover the intended behavior.
- Deterministic shopping tests and 11 existing party-planner assertions passed.
- Disposable API checks passed for Assist ownership/authentication, listed price mismatch, four evidence outcomes and existing delivery/pickup quotes. [API fixture](integration.py)
- Expo web export passed. Chromium passed at 320×568, 390×844 and 430×932 against a disposable catalogue. [Browser log](browser.log) · [Browser fixture](browser.py)
- Full backend regression: 710 passed, zero failed, one skipped for unavailable object storage. [Backend log](full-backend.log)

Native testing and real payments/orders were outside scope. Live shop operations and provider responses were unverified. Every test listing, confirmation reference and account was disposable.

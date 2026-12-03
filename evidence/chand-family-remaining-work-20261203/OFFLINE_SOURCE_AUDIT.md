# Offline Shop Mode source audit

The canonical checkout at `4645c267067ca418400070f46f1ac9d589964a61` was searched including tracked code, documentation and patches. The two retained source archives were searched across 451 and 465 Python, TypeScript, TSX and Markdown files respectively. Their exact offline-transaction phrase hit was an offline test harness for a catalogue import, with no purchase record. The recovered active application was separately searched for Offline Shop onboarding, directory, local-shop order, settlement, return and refund contracts.

| Recovered entry point | What it establishes |
| --- | --- |
| `frontend/app/shops.tsx`, `frontend/app/become-seller.tsx`, Shop model and directory routes in `backend/server.py` | Directory categories, seller settings and fulfilment/payment choices. |
| `frontend/app/order-tracking.tsx` and `_tracking_order` in `backend/server.py` | `local_shop` is a tracking kind that reads the same Grocery `orders` collection. |
| `backend/chand_premium.py` | The supported family spending input is completed Grocery with confirmed COD cash or linked provider capture. |
| `backend/chand_family.py`, `frontend/src/components/ChandFamily.tsx`, `backend/chand_family_documents.py` | Family API field is null and the screen and exports identify Offline Shop Mode spending as unavailable. |

Missing dependency is an authoritative Offline Shop Mode transaction record with a unique receipt ID, consent-bindable customer identity, merchant and item identities, confirmed completion and settlement state, amount and currency, settlement timestamp, and linked refund/cancellation records with independently auditable amounts. A date, tender configuration or store classification does not establish settlement. An approved source plus fixtures representing replay, duplicate capture, partial refund and reversal is needed. No Grocery or Restaurant transaction was reclassified.

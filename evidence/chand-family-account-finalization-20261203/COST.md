# Family Account cost and six-member feasibility

3 December 2026 (Asia/Kolkata). ₹99/month is an assessment input. This checkpoint adds no billing. Six is the default total family size, including the admin.

## Monthly usage assumptions

| Per household per month | Low | Medium | High, six members |
| --- | ---: | ---: | ---: |
| Active members | 2 | 4 | 6 |
| Report reads | 4 | 12 | 40 |
| PDF/XLSX exports | 1 | 4 | 12 |
| Shared-list writes | 10 | 50 | 200 |
| In-app notices at one unchanged threshold | 2 | 4 | 6 |
| Support minutes | 0 | 3 | 15 |

These are planning assumptions. At six consenting members, one report or export calls the Grocery summary up to 12 times across the selected and previous months. Those summaries can fetch payment and refund evidence per matching order, so seeded accounts with short histories are insufficient for a production sizing estimate. API and database time for representative historical purchase volumes, sustained concurrency, and load on full family documents need to be sampled. Exports are built in memory and returned directly. This path uses no durable export file storage or push provider, and bandwidth still applies to each download. Database storage includes membership, retained audit snapshots, invitation metadata, list items, notices and their indexes or backups. The disposable fixture records example latency and document/export sizes in [integration.log](integration.log).

## Monthly cost and break-even

Let F be verified monthly fixed cost for the allocated API and database capacity, observability, base support and backups. Let R be metered report cost, X export cost including rendering and egress, L shared-list write cost, N in-app notice operation cost, S support cost per minute, and D the monthly per-household storage and backup cost. Each input is in INR.

| Scenario | Variable monthly cost per household |
| --- | --- |
| Low | 4R + X + 10L + 2N + D |
| Medium | 12R + 4X + 50L + 4N + 3S + D |
| High | 40R + 12X + 200L + 6N + 15S + D |

The monthly operating cost for H active paying households is F + H × variable cost, using the mix of these scenarios. For each scenario, subtract applicable taxes and collection fees from ₹99 to obtain net receipts per household. Break-even paid households = ceiling(F ÷ (net receipts − variable monthly cost)) when contribution is positive. Non-positive contribution has no finite break-even. Net revenue, operating cost and break-even remain unquantified until the deployment region, actual Mongo/API/egress and retention rates, observed support time and internal labor rates, tax treatment and collection fees are verified. Support minutes and render/query costs are likely to diverge across the three profiles. ₹99 profitability and production readiness remain open.

## Limits and validation

The current app defaults to six members, bounds shared lists to 100 items, rate-limits report and export calls to 12/minute per active customer, and requires a filter when a result exceeds 500 product rows. An unchanged threshold yields at most one notice per opted-in member per family-month. Changes in threshold create distinct events. Keep the current limits and monitor report latency, Mongo reads per family-month, export bytes and support time before approving commercial limits. If load warrants it, separately approve monthly export quotas and operational metrics using measured production-like fixtures. Paid billing activation and production price validation remain pending.

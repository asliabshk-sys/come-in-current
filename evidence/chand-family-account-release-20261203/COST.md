# ₹99 Family Account assessment for India

3 December 2026 (Asia/Kolkata). ₹99 per month remains the proposed INR list price for one household of up to six. No billing or mobile push integration was provisioned.

## Deployment and rate verification

The source supports MongoDB through a configurable URI, the existing Emergent object-storage adapter, and Razorpay for other application workflows. It provides no verified Family production hosting plan, MongoDB tier, storage tariff, Razorpay subscription rate or approved device-push provider. Family reports generate files in API memory and consume outbound bandwidth only when downloaded. The current budget notice is an in-app database write. [Pricing access checks](price-access.log)

The Cloud proxy rejected CONNECT to each official pricing destination. No rates were verified from these pages and these services are reference candidates only. [Hosting](https://aws.amazon.com/lightsail/pricing/) · [MongoDB](https://www.mongodb.com/pricing) · [Storage](https://aws.amazon.com/s3/pricing/) · [Messaging](https://firebase.google.com/pricing) · [Payments](https://razorpay.com/pricing/)

## Six-member usage scenarios

| Per household per month | Low | Medium | High |
| --- | ---: | ---: | ---: |
| Members | 6 | 6 | 6 |
| Completed purchases across the two months queried in fixture | 60 | 180 | 360 |
| Assumed monthly report reads | 4 | 12 | 40 |
| Assumed monthly exports | 1 | 4 | 12 |
| Assumed monthly list writes | 10 | 50 | 200 |
| In-app notices at one unchanged threshold, upper bound | 6 | 6 | 6 |
| Assumed support minutes | 0 | 3 | 15 |

The counts for reads, writes and support are planning inputs. The six-member test uses real HTTP calls against a disposable MongoDB replica set populated with synthetic settled orders. It measures complete two-month reads and PDF generation with stored cash-collection evidence. View the raw durations, export sizes and family-document size in the workload log. Times are local wall-clock measurements with two reads per profile and one PDF. They do not establish a production latency objective, cost per operation or support wage. [Workload log](six_member_workload.release.log)

Monthly operations incur fixed API/database capacity, base backup, monitoring and support expenses. Per-family expenses can include query work, file rendering and egress, incremental indexed storage and backup retention, notification writes, list writes and metered support. A future approved payment or push path could introduce fees. Model support as minutes × a verified loaded cost per minute. Model each metered service using observed units × the selected tier’s official regional rate. No export storage or device-push bill exists in the current implementation.

## INR sensitivity model

The following inputs are deliberately hypothetical. They test the economics at ₹99 and are not provider prices, tax rates, market forecasts or production operating costs. Assume ₹89 net receipts per household after a combined hypothetical ₹10 reduction for tax/collection. Variable amounts below are total spending budgets per household encompassing the metered categories above.

| Scenario | Paid families | Gross receipts | Net receipts | Fixed cost input | Per-family variable input | Monthly operating cost | Monthly balance | Break-even families |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | 100 | ₹9,900 | ₹8,900 | ₹3,000 | ₹10 | ₹4,000 | ₹4,900 | 38 |
| Medium | 500 | ₹49,500 | ₹44,500 | ₹8,000 | ₹30 | ₹23,000 | ₹21,500 | 136 |
| High | 2,000 | ₹198,000 | ₹178,000 | ₹20,000 | ₹65 | ₹150,000 | ₹28,000 | 834 |

Operating cost = fixed cost + paid families × variable cost. Break-even = ceiling(fixed cost ÷ household contribution) when net receipts exceed variable cost. If variable cost reaches net receipts, the scenario has no finite break-even. Actual tax treatment, plan and region-specific quotes, collection fees, representative support effort and uptime commitments remain inputs. Profitability is open.

The report and export routes share the existing per-customer rate limit of 12 per minute and a 500-product result limit. The shared list has a 100-item cap. The background worker pages up to 50 candidate families per cycle and skips financial summary work once all eligible recipients have a recorded notice at the threshold. Measure higher-concurrency load, contention and rate-limit behavior before approving any commercial usage policy.

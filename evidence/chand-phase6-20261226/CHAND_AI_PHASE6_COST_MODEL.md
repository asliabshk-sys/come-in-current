# ₹99 six-member membership — Phase 6I, 26 December 2026 IST
Decision status: OWNER APPROVAL REQUIRED. No bill, payment, subscription, or provider activated. Current test entitlement settings show 9900 paise, 30 days, commercial_finalized=false, auto_renew=false. This is sensitivity arithmetic, not a forecast, quote, tax decision, or proof of sustainable capacity.
## Public candidate prices checked (not subscribed or approved)
- AWS Lightsail advertised Linux 2 GB candidate bundle USD 12/month: https://aws.amazon.com/lightsail/pricing/ . Regional availability, transfer/backup and sizing need quote.
- MongoDB Atlas dedicated service advertised starting USD 56.94/month: https://www.mongodb.com/pricing . Actual cluster, region, HA, backups, ingress/egress and capacity are not verified.
- Razorpay standard domestic gateway fee advertised 2% plus applicable GST: https://razorpay.com/pricing/ and https://razorpay.com/blog/razorpay-payment-gateway-pricing-explained/ . Promotions and product-specific recurring billing rates not assumed. Illustration uses 18% on fee only, not an adopted tax regime; verify invoice and accountant.
- Expo Push service documents no sending charge (rate limit applies): https://docs.expo.dev/push-notifications/faq/ ; FCM messaging listed no-cost: https://firebase.google.com/docs/projects/billing/firebase-pricing-plans . Transport is not the entire operational cost. Neither approved.
- AWS object storage price depends on region, class, requests and retrieval: https://aws.amazon.com/s3/pricing/ . No quoted Mumbai per-unit charge adopted. Storage below hypothetical.
- AI provider not selected, actual provider cost unknown. Illustrative input USD 0.50/output USD 2.00 per million tokens, 1500 input/200 output per request. Hypothetical FX INR 90/USD, not a verified current exchange rate. No claim this is an actual hosted model tariff.
## Hypothetical usage per six-member Family account/month
| Input | Low | Medium | High |
|---|---:|---:|---:|
| Paying family accounts | 100 | 500 | 2000 |
| Max seats per family | 6 | 6 | 6 |
| Report reads / exports / list changes | 4 / 1 / 10 | 12 / 4 / 50 | 40 / 12 / 200 |
| Hosted AI calls (all six members combined) | 30 | 120 | 360 |
| $12 app instances / Atlas starting unit | 1 / 1 | 2 / 1 | 4 / 2 |
| Monitoring/admin fixed INR/month | 1000 | 3000 | 8000 |
| Storage variable INR/family | 1 | 2 | 5 |
| Notifications+worker variable INR/family | 0.30 | 0.60 | 1.20 |
| Support minutes @ hypothetical INR 2/min | 1 | 3 | 12 |
| Other operations variable INR/family | 1 | 2 | 4 |
| Refund exposure reserve % of price | 1% | 2% | 5% |
## Decimal-calculated sensitivity (INR)
Gateway fee per family = 99 × 0.02 = 1.98; example fee tax = 0.3564. Actual invoice rounding, subscription GST, taxes/duties on hosting/AI, settlement timing, international/recurring and disputes may differ. Below excludes unknown subscription tax and those unpriced extras. Use actual tax as a separate input before making decisions. No real provider price for AI or actual measured throughput assumed.
| Output | Low | Medium | High |
|---|---:|---:|---:|
| Gross revenue/family | 99.00 | 99.00 | 99.00 |
| Hosting fixed | 1080.00 | 2160.00 | 4320.00 |
| DB candidate fixed | 5124.60 | 5124.60 | 10249.20 |
| Total fixed incl operations | 7204.60 | 10284.60 | 22569.20 |
| AI variable/family | 3.105 | 12.420 | 37.260 |
| Gateway + illustrative fee tax/family | 2.3364 | 2.3364 | 2.3364 |
| Refund exposure/family | 0.99 | 1.98 | 4.95 |
| Total variable/family | 10.7314 | 27.3364 | 78.7464 |
| Contribution/family before unknowns | 88.2686 | 71.6636 | 20.2536 |
| Monthly operating cost | 8277.74 | 23952.80 | 180062.00 |
| Gross less modeled cost (NOT profit) | 1622.26 | 25547.20 | 17938.00 |
| Break-even families (model-only ceiling) | 82 | 144 | 1115 |
Formula: fixed = (USD-host × instance count + USD-DB × DB units) × illustrative FX + operations; AI = calls × ((1500 × input rate + 200 × output rate)/1,000,000) × FX. Variable = AI + storage + worker + support + other + refund reserve + gateway + fee tax. Contribution = 99 − variable − applicable subscription tax (unknown and excluded from example); if nonpositive no break-even. Break-even = ceil(fixed/contribution) assuming fixed capacity adequate, which is NOT measured. Exact Decimal arithmetic used; two-decimal monthly amounts shown.
High usage risk: at modeled 360 AI requests and 12 support minutes contribution is only 20.25 before unknown expense/tax; another 200 model calls at illustrative ₹0.1035 each would consume ₹20.70. Validate per-seat usage, cache, quotas, peak load, read/export/storage, support, user consent and provider actual unit costs before commercial approval; no proposed caps activated. A prior observed localhost single report and list write latency are not capacity or production pricing. No claim profitability. Owner and accountant must approve actual billing term, fee/tax/refund policy, provider quotes and observed usage evidence.

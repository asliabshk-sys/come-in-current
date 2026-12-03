# India push, cost and deletion review

3 December 2026 (Asia/Kolkata). The previous approval permits a reversible account-deletion request and India/INR planning. Mobile push remains unapproved. The official pricing and legal sites below returned HTTP CONNECT 403 from this environment. Vendor descriptions identify options for review. Current terms, rates, and legal applicability remain unverified. [Request results](official-source-access.log)

## Mobile push options

| Candidate | Integration shape | India pricing and deployment inputs required |
| --- | --- | --- |
| Expo Push Service | Expo notification client and Expo push tokens, APNs configuration for iOS, FCM configuration for Android, authenticated backend sender and Expo receipt processing. Fits the existing Expo app build. | Verify current service terms, any plan/build charges, receipt limits, quotas, data handling and regional commitments. [Expo FAQ](https://docs.expo.dev/push-notifications/faq/) |
| Firebase Cloud Messaging directly | Native app SDK and per-platform FCM device tokens, Firebase project and service identity, APNs top-level credential for iOS, backend HTTP v1 or Admin SDK, and device token rotation. | Verify official India terms including FCM service, surrounding cloud resources, operational charges, quotas and data handling. [Firebase pricing](https://firebase.google.com/pricing) · [FCM documentation](https://firebase.google.com/docs/cloud-messaging) |
| Amazon SNS Mobile Push | AWS platform application and per-device endpoint resources, APNs/FCM credential management, server IAM, delivery logging and endpoint cleanup. Adds AWS infrastructure to the current app. | Verify support and prices for the actual India region and platform types. Check publishes, delivery, logs, retries and data transfer. [SNS pricing](https://aws.amazon.com/sns/pricing/) |

The existing Family worker creates in-app notification records only. The notification API reports push as unconfigured. All candidates would need explicit opt-in, server-owned token registration and logout/revocation, minimal push payloads, a durable outbox with stable message keys and bounded retry, invalid-token cleanup, real-device coverage and approval for provider credentials, hosting region and data processing. An approved pilot would use disposable device tokens and preserve the existing in-app flow. Provider selection and enablement require owner approval.

## ₹99 six-member economics

The previous checkpoint measured six accounts across 60, 180 and 360 synthetic orders over two months. Use those observations for engineering workload sizing. They do not establish hosted rates or representative support time. [Measured workload](../chand-family-account-release-20261203/six_member_workload.release.log)

| Monthly assumption or sensitivity input per family | Low | Medium | High |
| --- | ---: | ---: | ---: |
| Report reads / exports / list writes | 4 / 1 / 10 | 12 / 4 / 50 | 40 / 12 / 200 |
| In-app notices at one unchanged threshold, upper bound | 6 | 6 | 6 |
| Support minutes, planning assumption | 0 | 3 | 15 |
| Paid families used for operating-cost sensitivity | 100 | 500 | 2,000 |
| India hosting/database base cost assumption | ₹3,000 | ₹8,000 | ₹20,000 |
| Per-family variable budget for metered resources and support | ₹10 | ₹30 | ₹65 |
| Gross ₹99 receipts | ₹9,900 | ₹49,500 | ₹198,000 |
| Net receipts assuming hypothetical ₹10 deductions per family | ₹8,900 | ₹44,500 | ₹178,000 |
| Monthly operating cost at those inputs | ₹4,000 | ₹23,000 | ₹150,000 |
| Monthly balance after operating cost | ₹4,900 | ₹21,500 | ₹28,000 |
| Break-even families at those inputs | 38 | 136 | 834 |

All rupee costs other than the proposed ₹99 are explicit hypothetical sensitivity inputs inherited from the prior assessment. None are provider quotes. Break-even is ceiling(fixed costs ÷ (net subscription receipts per family − variable costs per family)), only when contribution is positive. A sensitivity balance above zero does not establish production profitability.

To replace the assumptions, capture the provider, service, India region, plan, billing unit, currency, date, applicable taxes and rate for each input. The minimum model includes API instance hours and autoscaling, MongoDB compute/storage/backup/IO and egress, object storage and outbound downloads, notification requests and logs, payment/subscription processing and tax deductions, and support hours at the actual fully loaded rate. Export files are currently built in memory and delivered directly. Existing workloads incur no push delivery or persistent export storage by this feature. [Hosting](https://aws.amazon.com/lightsail/pricing/) · [Database](https://www.mongodb.com/pricing) · [Storage](https://aws.amazon.com/s3/pricing/) · [Payment](https://razorpay.com/pricing/)

## Retention and irreversible deletion gates

The existing transaction revokes sessions, reset tokens and invitations and records a review-pending request. It preserves financial and audit records. Keep that transaction and review status in place.

Potential statutory review areas for qualified Indian counsel include the Digital Personal Data Protection Act and commencement instruments for data-principal erasure and lawful retention, CGST Act record-retention duties for a registered entity, Companies Act books and vouchers obligations if the operator is covered, and payment or anti-money-laundering record duties only if the operator is a covered entity. Check litigation, investigation, chargeback and other legal holds separately. No legal duration has been adopted. [India Code](https://www.indiacode.nic.in/) · [MeitY](https://www.meity.gov.in/) · [CBIC GST](https://cbic-gst.gov.in/)

| Data class | Review decision needed |
| --- | --- |
| Account profile, device tokens, preferences and personal notes | Decide erasure scope, verification and notification rules, and which identifiers may be irreversibly removed after pending obligations clear. |
| Orders, tax records, invoices, payouts, payment references, refunds and reconciliation | Determine controller/registered-entity duties, record types and retention start dates. Specify which direct identifiers may be removed without destroying traceability. |
| Account-deletion requests, financial audits and security records | Set retention and access roles, approval evidence, holds, and which actor links, if any, may be replaced. |
| Backups and restored copies | Define purge windows, hold rules, restore-time treatment and evidence that restricted records cannot regain customer access. |

Before enabling irreversible execution, obtain a counsel-approved schedule and anonymization field map, designate reviewer permissions and a verified hold check, and approve an auditable release action. Test those decisions with disposable data before production use. The reversible request remains the maximum approved operation in this checkpoint.

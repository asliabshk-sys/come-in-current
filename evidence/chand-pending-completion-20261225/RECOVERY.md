# Source recovery order
Use an isolated extraction of archives/COME-IN-COMPLETE-MASTER-SOURCE-20261122-current-state-sanitized.zip, SHA-256 4cb8a397bee482b263e9b2f3ccf60d5818d20b42ecd60ef6c2bcc9fe6b041e33. Replay all 42 paths in evidence/task-9-final/coupon-master-campaign-20261128/final-patch-order.txt from repository root, checking each with git apply --check against application root. Then apply patches/<name>.patch in this order (copy tracked frontend/assets/chand-ai/*.png to the recovered corresponding directory before original artwork patch):
chand-ai-text-ui-phase1
chand-ai-original-artwork
chand-ai-advanced-shopping
chand-ai-final-shopping
chand-premium-private-history-and-budget
chand-premium-family-account
chand-premium-family-reporting
chand-premium-family-finalization
chand-premium-family-release-readiness
chand-family-refund-audit-reconciliation

Finally apply patches/chand-pending-local-safeguards-20261225.patch. SHA-256: 71abb0391af9defe27089aed01f28cfd83fce7616bb46cc7a598b67fb510ab2e

Then apply patches/chand-pending-assistant-regression-20261225.patch (test only). SHA-256: c107d31c4665732da93bd203309635b16762d116582c4b13ba3519b997c41944

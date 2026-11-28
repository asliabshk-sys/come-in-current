# Coupon campaign recovery baseline

Repository `asliabshk-sys/come-in-current`, branch `work`. The fetched starting commit was `90c3eebc35c1be1f3984c23a5f543581df80e413`.

The repository's source delivery uses a sanitized archive and ordered patches. The November 22 archive SHA-256 matched `4cb8a397bee482b263e9b2f3ccf60d5818d20b42ecd60ef6c2bcc9fe6b041e33`. A new extraction replayed the recorded patch sequence and matched 296 backend and frontend files in `/workspace/coupon-recovered`. The online-only reconciliation patch SHA-256 matched `85254f8030aaec331b6f71b05543e2eb30d9e7e912b9e3fb233de0a98ac6b0ed`. Its reverse application check passed against the recovered source, confirming that the fix and tests were already integrated. [Recovery report](../coupon-campaign-recovery-20261128/REPORT.md) · [Patch order](../coupon-campaign-recovery-20261128/patch-order.txt)

The following command ran from the recovered source on Python 3.11 with the isolated MongoDB replica set, synthetic fixtures and `COMEIN_RUN_LOCAL_PAYMENT_TESTS=1`. It exited 0 with 77 passed, zero failed, zero skipped and nine framework warnings. [Fresh baseline log](baseline-focused.log)

```bash
python -m pytest -q -n 0 --tb=short backend/tests/test_task9_*.py backend/tests/test_restaurant_pricing.py backend/tests/test_shared_system_integration_contract.py backend/tests/test_{grocery,restaurant}_capture_transaction_offline.py backend/tests/test_grocery_refund_local_integration.py backend/tests/test_restaurant_refund_webhook_transaction_offline.py backend/tests/test_payment_webhook_local_integration.py backend/tests/test_final_payment_transition_races.py
```

This checkpoint preserves the source patch, reconstruction order, recovery evidence and continuation notes. Earlier full regression and frontend logs are retained as historical evidence. No production access or external financial operations were used.

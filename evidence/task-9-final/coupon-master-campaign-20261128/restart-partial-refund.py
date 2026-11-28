"""Verify coupon funding reversal replay across two local API processes."""
from contextlib import contextmanager
import os
import subprocess
import sys
import time
from uuid import uuid4

from bson import ObjectId
from pymongo import MongoClient
import requests


BASE = "http://127.0.0.1:8310/api"
MONGO_URL = "mongodb://127.0.0.1:27018/?replicaSet=rs0"
DATABASE = "comein_disposable_coupon_partial_restart_" + uuid4().hex[:12]


@contextmanager
def running_api():
    env = dict(os.environ, APP_ENV="test", MONGO_URL=MONGO_URL, DB_NAME=DATABASE,
               MONGO_EXPECTED_DB_NAME=DATABASE)
    with subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", "8310"],
        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ) as process:
        try:
            for _ in range(60):
                if process.poll() is not None:
                    raise RuntimeError("Fixture API exited during startup")
                try:
                    if requests.get(BASE + "/", timeout=1).ok:
                        break
                except requests.ConnectionError:
                    pass
                time.sleep(0.25)
            else:
                raise RuntimeError("Fixture API startup timed out")
            login = requests.post(BASE + "/auth/login", json={
                "email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"],
            }, timeout=10)
            login.raise_for_status()
            yield {"Authorization": f"Bearer {login.json()['token']}"}
        finally:
            process.terminate()
            process.wait(timeout=15)


def main():
    with MongoClient(MONGO_URL) as mongo:
        db = mongo[DATABASE]
        order_id = ObjectId()
        path = f"{BASE}/admin/financial/coupons/grocery/{order_id}/partial-restoration"
        selection = {"refund_id": "fixture-refund", "original_line_quantities": {"0": 1}}
        try:
            with running_api() as admin:
                db.financial_policy_drafts.insert_one({
                    "_id": "coupon:RESTARTREFUND", "spent_paise": 200, "redemptions": 1,
                })
                db.orders.insert_one({
                    "_id": order_id, "customer_id": "fixture-buyer", "total": 8, "refund_status": "partially_refunded",
                    "refunded_amount_paise": 400,
                    "coupon_redemption": {
                        "code": "RESTARTREFUND", "channel": "grocery", "state": "spent",
                        "discount_paise": 200, "restore_confirmed_partial_refund": True,
                        "item_quantities": {"0": 2}, "item_value_paise": {"0": 1000},
                        "item_discount_paise": {"0": 200}, "funding_paise": {"advertiser": 120, "come_in": 80},
                        "item_funding_paise": {"0": {"advertiser": 120, "come_in": 80}},
                    },
                })
                db.grocery_payments.insert_one({
                    "order_id": str(order_id), "customer_id": "fixture-buyer",
                    "amount": 8, "status": "paid", "currency": "INR", "gateway_payment_id": "pay_fixture",
                    "refund_status": "partially_refunded", "refunded_amount_paise": 400,
                    "provider_refunds": {"fixture-refund": {"id": "fixture-refund", "status": "processed", "amount": 400}},
                })
                applied = requests.post(path, headers=admin, json=selection, timeout=10)
                applied.raise_for_status()
                assert applied.json()["restored_funding_paise"] == {"advertiser": 60, "come_in": 40}

            with running_api() as admin:
                replay = requests.post(path, headers=admin, json=selection, timeout=10)
                replay.raise_for_status()
                assert replay.json() == applied.json()
                conflict = requests.post(path, headers=admin, json={
                    **selection, "original_line_quantities": {"0": 2},
                }, timeout=10)
                assert conflict.status_code == 409
                assert db.financial_policy_drafts.find_one({"_id": "coupon:RESTARTREFUND"})["spent_paise"] == 100
                assert db.financial_audit.count_documents({
                    "order_id": str(order_id), "action": "grocery_coupon_partially_released",
                }) == 1
                print("PASS after API restart a partial mixed-funding reversal replay applied zero additional movements")
        finally:
            mongo.drop_database(DATABASE)


if __name__ == "__main__":
    main()

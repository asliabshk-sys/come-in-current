"""Verify Family refund attribution across two periods using disposable Mongo and HTTP."""
from datetime import datetime, timedelta, timezone
import os
from uuid import uuid4
from zoneinfo import ZoneInfo

from bson import ObjectId
from pymongo import MongoClient
import requests

API = "http://127.0.0.1:8374/api"
PREMIUM = "/chand/premium"
BASE = PREMIUM + "/family"
db = MongoClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")["comein_disposable_family_evidence_api"]
session = requests.Session()


def call(method, path, *, token=None, body=None, expected=200):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    response = session.request(method, API + path, json=body, headers=headers, timeout=15)
    assert response.status_code == expected, (path, response.status_code, response.text)
    return response.json()


operator = call("POST", "/auth/login", body={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]})["token"]
user = call("POST", "/auth/register", body={
    "email": f"{uuid4().hex}@fixture.example", "password": uuid4().hex, "name": "Period fixture",
})
owner, uid = user["token"], user["user"]["id"]
call("PUT", PREMIUM + f"/test-entitlements/{uid}", token=operator, body={"status": "active"})
call("POST", BASE, token=owner, body={"name": "Refund periods fixture"}, expected=201)
call("PUT", BASE + "/preferences", token=owner, body={"share_totals": True, "use_shared_list": True})
call("PUT", BASE + "/category-consent", token=owner, body={"enabled": True})
call("PUT", BASE + "/product-consent", token=owner, body={"enabled": True})

now = datetime.now(timezone.utc)
ist = ZoneInfo("Asia/Kolkata")
local_now = now.astimezone(ist)
previous = local_now.replace(day=1, hour=0, minute=0, second=0, microsecond=0) - timedelta(hours=1)
db.chand_premium_families.update_one({"members.user_id": uid}, {"$set": {
    f"members.$.{field}": previous - timedelta(days=1)
    for field in ("sharing_since", "category_since", "product_since")
}})
product = str(ObjectId())


def seed_period(paid_at, refund_amounts):
    oid = ObjectId()
    item = {"category_id": "grains", "product_id": product, "name": "चावल · ਪੰਜਾਬੀ ਆਟਾ", "price": 30, "qty": 3}
    refunded = sum(refund_amounts)
    db.orders.insert_one({
        "_id": oid, "customer_id": uid, "total": 85, "status": "delivered", "paid_at": paid_at,
        "payment_method": "online_razorpay", "payment_status": "paid", "coupon_discount": 5, "items": [item],
        "coupon_redemption": {"code": "FIXTURE", "state": "spent", "redemption_id": str(oid),
                             "discount_paise": 500, "item_discount_paise": {"0": 500},
                             "item_value_paise": {"0": 9000}, "item_quantities": {"0": 3},
                             "partially_released_quantities": {"0": len(refund_amounts)}},
        "refunded_amount_paise": refunded,
    })
    refund_ids = ["z-first", "a-second"]
    # Insert reverse chronology to exercise order-independent cursor handling.
    for index in reversed(range(len(refund_amounts))):
        refund_id = refund_ids[index]
        db.financial_audit.insert_one({"_id": f"coupon-partial:grocery:{oid}:{refund_id}",
            "action": "coupon_partial_line_allocation", "order_id": str(oid), "order_kind": "grocery",
            "coupon_code": "FIXTURE", "refund_id": refund_id, "line_indexes": ["0"], "quantities": {"0": 1},
            "include_tax": False, "created_at": paid_at + timedelta(minutes=index + 1)})
    return db.grocery_payments.insert_one({
        "customer_id": uid, "order_id": str(oid), "amount": 85, "status": "paid", "currency": "INR",
        "gateway": "razorpay", "gateway_order_id": uuid4().hex, "gateway_payment_id": uuid4().hex,
        "provider_refunds": {rid: {"id": rid, "status": "processed", "amount": amount}
                             for rid, amount in zip(refund_ids, refund_amounts)},
        "refunded_amount_paise": refunded, "refund_status": "partially_refunded",
    }).inserted_id


seed_period(previous, [2833])
current = seed_period(now, [2833, 2833])
path = BASE + f"/reports/{local_now:%Y-%m}?product_id={product}"
report = call("GET", path, token=owner)
assert report["offline_shop_mode_paise"] is None
assert report["supported_spending_paise"] == 2834
assert report["supported_refunds_paise"] == 5666
assert report["products"][0]["amount_paise"] == 2834
assert report["products"][0]["previous_paise"] == 5667
assert report["product_unattributed_paise"] == 0
call("GET", path, expected=401)
db.grocery_payments.update_one({"_id": current}, {"$set": {
    "provider_refunds.z-first.amount": 2834, "provider_refunds.a-second.amount": 2832,
}})
report = call("GET", path, token=owner)
assert report["supported_spending_paise"] == report["product_unattributed_paise"] == 2834
assert report["products"][0]["amount_paise"] == 0
assert report["products"][0]["previous_paise"] == 5667
call("PUT", BASE + "/product-consent", token=owner, body={"enabled": False})
report = call("GET", path, token=owner)
assert report["products"] == []
assert report["product_unattributed_paise"] == 2834
assert report["previous_month"]["supported_spending_paise"] == 5667
print("PASS current/prior audited allocations 2834/5667 paise, offsetting refunds held Unallocated, unchanged totals, authorization and consent withdrawal")

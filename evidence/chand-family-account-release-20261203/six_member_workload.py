"""Synthetic six-member load through authenticated Family Account HTTP endpoints."""
from datetime import datetime, timedelta, timezone
import os
from statistics import median
from time import perf_counter
from uuid import uuid4
from zoneinfo import ZoneInfo

from bson import BSON, ObjectId
from pymongo import MongoClient
import requests

API = "http://127.0.0.1:8364/api"
BASE = "/chand/premium/family"
db = MongoClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")["comein_disposable_family_completion_release_api"]
session = requests.Session()
now = datetime.now(timezone.utc)
local = now.astimezone(ZoneInfo("Asia/Kolkata"))
prev = local.replace(day=1, hour=0, minute=0, second=0, microsecond=0) - timedelta(hours=1)
month = local.strftime("%Y-%m")


def call(method, path, token=None, body=None, expected=200):
    response = session.request(method, API + path, json=body, timeout=30,
                               headers={"Authorization": f"Bearer {token}"} if token else {})
    assert response.status_code == expected, (path, response.status_code, response.text[:250])
    return response


operator = call("POST", "/auth/login", body={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]}).json()["token"]
members = []
for _ in range(6):
    email = f"{uuid4().hex}@fixture.example"
    result = call("POST", "/auth/register", body={"name": "Load fixture", "email": email, "password": uuid4().hex}).json()
    token, uid = result["token"], result["user"]["id"]
    call("PUT", f"/chand/premium/test-entitlements/{uid}", operator, {"status": "active"})
    if not members:
        leader = token
        call("POST", BASE, leader, {"name": "Six-member synthetic workload"}, 201)
        call("PUT", BASE + "/preferences", leader, {"share_totals": True, "use_shared_list": True})
    else:
        invite = call("POST", BASE + "/invitations", leader, {"email": email}, 201).json()
        call("POST", BASE + "/join", token, {"code": invite["code"], "share_totals": True, "sharing_terms_version": 1})
    call("PUT", BASE + "/category-consent", token, {"enabled": True})
    call("PUT", BASE + "/product-consent", token, {"enabled": True})
    members.append(uid)

family = db.chand_premium_families.find_one({"members.user_id": members[0]})
assert family["member_limit"] == len(family["members"]) == 6
db.chand_premium_families.update_one({"_id": family["_id"]}, {"$set": {
    "members.$[].sharing_since": prev - timedelta(days=1), "members.$[].category_since": prev - timedelta(days=1),
    "members.$[].product_since": prev - timedelta(days=1)}})
product = str(ObjectId())
item = {"category_id": "grains", "product_id": product, "name": "चावल · ਪੰਜਾਬੀ ਆਟਾ", "price": 10, "qty": 1}


def seed(orders_per_member, previous_orders):
    rows = []
    audits = []
    for owner in members:
        for offset in range(previous_orders, orders_per_member):
            completed = prev if offset % 2 else now
            order_id = ObjectId()
            rows.append({"_id": order_id, "customer_id": owner, "total": 10, "status": "delivered", "items": [item],
                         "payment_method": "cod", "payment_status": "cash_collected", "cash_collection_confirmed_at": completed,
                         "cash_collection_confirmed_by": "fixture-operator"})
            audits.append({"action": "manual_cash_collection_confirmed", "order_id": str(order_id), "order_kind": "grocery",
                           "actor_id": "fixture-operator", "created_at": completed, "order_total_at_confirmation": 10})
    db.orders.insert_many(rows)
    db.financial_audit.insert_many(audits)


path = BASE + f"/reports/{month}"
previous_count = 0
for label, count in (("low", 10), ("medium", 30), ("high", 60)):
    seed(count, previous_count)
    previous_count = count
    elapsed = []
    for _ in range(2):
        t0 = perf_counter()
        report = call("GET", path, leader).json()
        elapsed.append((perf_counter() - t0) * 1000)
        assert report["supported_spending_paise"] == 6 * count // 2 * 1000
        assert report["products"][0]["previous_paise"] == report["supported_spending_paise"]
    t0 = perf_counter()
    pdf = call("GET", path + "/export/pdf", leader).content
    pdf_ms = (perf_counter() - t0) * 1000
    print(f"{label}: 6 members, {6*count} completed test orders across two months, "
          f"report median of 2 {median(elapsed):.1f} ms, single PDF {pdf_ms:.1f} ms / {len(pdf)} bytes")

# Use the actual verified-capture query and recorded coupon restoration audit.
oid = ObjectId()
coupon_product = str(ObjectId())
current = {"_id": oid, "customer_id": members[0], "total": 85, "status": "delivered", "paid_at": now,
           "payment_method": "online_razorpay", "payment_status": "paid", "coupon_discount": 5,
           "items": [{**item, "product_id": coupon_product, "price": 30, "qty": 3, "name": "Coupon rice"}],
           "coupon_redemption": {"code": "FIXTURE", "state": "spent", "redemption_id": str(oid),
               "discount_paise": 500, "item_discount_paise": {"0": 500}, "item_value_paise": {"0": 9000},
               "item_quantities": {"0": 3}, "partially_released_quantities": {"0": 1}},
           "refunded_amount_paise": 2833}
db.orders.insert_one(current)
db.grocery_payments.insert_one({"customer_id": members[0], "order_id": str(oid), "amount": 85,
    "status": "paid", "currency": "INR", "gateway": "razorpay", "gateway_order_id": uuid4().hex,
    "gateway_payment_id": uuid4().hex, "provider_refunds": {"part": {"id": "part", "status": "processed", "amount": 2833}},
    "refunded_amount_paise": 2833, "refund_status": "partially_refunded"})
missing = call("GET", path + f"?product_id={coupon_product}", leader).json()
assert missing["products"] == [] and missing["product_unattributed_paise"] == 5667
db.financial_audit.insert_one({"_id": f"coupon-partial:grocery:{oid}:part", "action": "coupon_partial_line_allocation",
    "order_id": str(oid), "order_kind": "grocery", "coupon_code": "FIXTURE", "refund_id": "part",
    "line_indexes": ["0"], "quantities": {"0": 1}, "include_tax": False})
verified = call("GET", path + f"?product_id={coupon_product}", leader).json()
assert verified["products"][0]["amount_paise"] == 5667 and verified["supported_refunds_paise"] == 2833
assert verified["product_unattributed_paise"] == 0
print(f"PASS audited ₹28.33 refund on ₹85 captured; ₹56.67 attributed with complete audit, otherwise unallocated. "
      f"Six-member family BSON: {len(BSON.encode(db.chand_premium_families.find_one({'_id': family['_id']})))} bytes")

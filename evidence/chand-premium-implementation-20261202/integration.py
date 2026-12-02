from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import os
from uuid import uuid4

import requests
from pymongo import MongoClient

BASE = "http://127.0.0.1:8330/api"
DB = MongoClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")["comein_disposable_chand_premium"]
prefix = "/chand/premium"


def call(method, path, token=None, data=None, status=200):
    response = requests.request(method, BASE + path,
        headers={"Authorization": f"Bearer {token}"} if token else {}, json=data, timeout=12)
    assert response.status_code == status, (path, response.status_code, response.text)
    return response.json()


def customer():
    return call("POST", "/auth/register", data={"name": "Premium fixture",
        "email": f"premium-{uuid4().hex[:12]}@fixture.example", "password": uuid4().hex})


admin = call("POST", "/auth/login", data={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]})["token"]
alice, bob = customer(), customer()
token, other = alice["token"], bob["token"]
grant = prefix + "/test-entitlements/" + alice["user"]["id"]
conversations = prefix + "/conversations"
budget = prefix + "/budgets/2026-12"
call("GET", conversations, status=401)
call("GET", conversations, token, status=403)
call("PUT", grant, token, {"status": "active"}, 403)
for state in ("pending", "expired", "cancelled"):
    call("PUT", grant, admin, {"status": state})
    call("GET", conversations, token, status=403)
call("PUT", grant, admin, {"status": "active"})
call("PUT", prefix + "/test-entitlements/" + bob["user"]["id"], admin, {"status": "active"})
assert call("GET", prefix + "/entitlement", token)["proposed_price_paise"] == 9900
payload = {"revision": 0, "title": "Shopping", "messages": [{"role": "user", "text": "चीनी चाहिए"}], "lines": []}
call("POST", conversations, token, {**payload, "owner_id": bob["user"]["id"]}, 422)
record = call("POST", conversations, token, payload, 201)
path = conversations + "/" + record["conversation_id"]
call("GET", path, other, status=404)
call("DELETE", path, other, status=404)
assert call("GET", conversations, other) == []
assert call("GET", path, token)["messages"] == payload["messages"]

def update():
    return requests.put(BASE + path, json={**payload, "revision": 1},
        headers={"Authorization": f"Bearer {token}"}, timeout=10).status_code

with ThreadPoolExecutor(2) as pool:
    assert sorted(pool.map(lambda _: update(), range(2))) == [200, 409]
assert DB.chand_premium_conversations.count_documents({"owner_id": alice["user"]["id"]}) == 1
assert call("GET", path, token)["revision"] == 2
call("PUT", prefix + "/budgets/2026-2", token, {"amount_paise": 10000}, 422)
call("PUT", budget, token, {"amount_paise": 25000})
buyer = alice["user"]["id"]
inside = datetime(2026, 11, 30, 18, 30, tzinfo=timezone.utc)
outside = datetime(2026, 11, 30, 18, 29, tzinfo=timezone.utc)
for moment, value, status in ((inside, 100, "delivered"), (outside, 55, "delivered"), (inside, 90, "cancelled")):
    order = {"customer_id": buyer, "total": value, "status": status, "payment_method": "cod",
             "payment_status": "cash_collected", "cash_collection_confirmed_at": moment,
             "cash_collection_confirmed_by": "fixture-operator"}
    order_id = DB.orders.insert_one(order).inserted_id
    DB.financial_audit.insert_one({"action": "manual_cash_collection_confirmed", "order_id": str(order_id), "order_kind": "grocery",
        "actor_id": "fixture-operator", "created_at": moment, "order_total_at_confirmation": value})
order = DB.orders.insert_one({"customer_id": buyer, "total": 50, "status": "delivered", "paid_at": inside,
    "payment_method": "online_razorpay", "payment_status": "paid", "refunded_amount_paise": 2000}).inserted_id
DB.grocery_payments.insert_one({"customer_id": buyer, "order_id": str(order), "amount": 50, "status": "paid", "currency": "INR",
    "gateway": "razorpay", "gateway_order_id": "fixture_order", "gateway_payment_id": "fixture_payment",
    "provider_refunds": {"fixture": {"id": "fixture", "amount": 2000, "status": "processed"}},
    "refunded_amount_paise": 2000, "refund_status": "partially_refunded"})
report = call("GET", budget, token)
assert report["supported_spending_paise"] == 13000, report
assert report["supported_remaining_paise"] == 12000 and report["included_orders"] == 2
assert call("GET", budget, other)["supported_spending_paise"] == 0
call("PUT", grant, admin, {"status": "expired"})
call("GET", budget, token, status=403)
call("GET", path, token, status=403)
call("DELETE", path, token)
assert not DB.chand_premium_conversations.find_one({"owner_id": buyer})
print("PASS entitlement denial, admin grants, cross-user isolation, concurrent revision conflict, expired deletion, budget ownership and IST boundary, COD and partial refund arithmetic")

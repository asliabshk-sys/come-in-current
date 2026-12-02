import os
from uuid import uuid4

import requests
from pymongo import MongoClient

BASE = "http://127.0.0.1:8326/api"
database = MongoClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")["comein_disposable_chand_final"]
run = uuid4().hex[:10]

def call(method, path, *, token=None, data=None, code=200):
    headers = {"Authorization": "Bearer " + token} if token else {}
    result = requests.request(method, BASE + path, headers=headers, json=data, timeout=10)
    assert result.status_code == code, (path, result.status_code, result.text)
    return result.json()


def register(label):
    return call("POST", "/auth/register", data={"name": label, "email": f"{label}-{run}@fixture.example",
                     "password": "Test fixture " + uuid4().hex})["token"]


buyer, other = register("buyer"), register("other")
admin = call("POST", "/auth/login", data={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]})["token"]

database.products.delete_many({"brand": "Chand QA"})
database.shops.delete_many({"name": {"$in": ["Chand Far Shop", "Chand Near Shop", "Chand Tie Shop"]}})

def create_listing(shop, price):
    shop_id = str(database.shops.insert_one({"name": shop, "status": "approved", "delivery_available": True,
                                            "pickup_available": True, "payment_methods": ["cod"]}).inserted_id)
    product_id = str(database.products.insert_one({"name": "Sugar", "brand": "Chand QA", "unit": "1 kg",
        "price": price, "stock": 5, "available": True, "shop_id": shop_id, "category_id": "grocery"}).inserted_id)
    return shop_id, product_id

far, near, tie = [create_listing(name, price) for name, price in [
    ("Chand Far Shop", 20), ("Chand Near Shop", 22), ("Chand Tie Shop", 20),
]]
request = {"shop_id": near[0], "reason": "Verify sugar for the disposable QA run",
           "shopping_item": {"product_id": near[1], "quantity": 1, "listed_subtotal_paise": 2200}}
call("POST", "/requests/assist", data=request, code=401)
call("POST", "/requests/assist", token=buyer, data={**request, "shop_id": far[0]}, code=404)
call("POST", "/requests/assist", token=buyer, data={**request,
     "shopping_item": {**request["shopping_item"], "listed_subtotal_paise": 999}}, code=409)
record = call("POST", "/requests/assist", token=buyer, data=request)
assert record["status"] == "pending"
assert call("GET", "/requests/assist/mine", token=other) == []
assert call("GET", "/requests/assist/mine", token=buyer)[0]["id"] == record["id"]
call("GET", "/requests/assist/mine", code=401)
path = f'/admin/requests/assist/{record["id"]}/shop-verification'
evidence = {"outcome": "available", "confirmed_subtotal_paise": 2200, "evidence_reference": "Disposable test fixture"}
call("PATCH", path, token=other, data=evidence, code=403)
call("PATCH", path, token=admin, data={**evidence, "confirmed_subtotal_paise": None}, code=422)
assert call("PATCH", path, token=admin, data=evidence)["state"] == "verified"
closed = call("GET", "/requests/assist/mine", token=buyer)[0]["shop_verification"]
assert "evidence_reference" not in closed
call("PATCH", path, token=admin, data={**evidence, "confirmed_subtotal_paise": 2400}, code=409)
cart = {"items": [{"product_id": near[1], "qty": 1}], "expected_subtotal_paise": 2200}
call("POST", "/assistant/cart-confirmation", data=cart, code=401)
call("POST", "/assistant/cart-confirmation", token=buyer, data={**cart, "expected_subtotal_paise": 2100}, code=409)
assert call("POST", "/assistant/cart-confirmation", token=buyer, data=cart)["shop_id"] == near[0]
assert database.grocery_quotes.count_documents({"status": "chand_cart_confirmed"}) == 1
for data, state in [
    ({**evidence, "confirmed_subtotal_paise": 2400}, "price_changed"),
    ({**evidence, "outcome": "unavailable", "confirmed_subtotal_paise": None}, "unavailable"),
    ({**evidence, "outcome": "verification_failed", "confirmed_subtotal_paise": None}, "verification_failed"),
]:
    request_id = call("POST", "/requests/assist", token=buyer, data=request)["id"]
    endpoint = f"/admin/requests/assist/{request_id}/shop-verification"
    assert call("PATCH", endpoint, token=admin, data=data)["state"] == state
    if state != "verification_failed":
        call("POST", "/assistant/cart-confirmation", token=buyer, data=cart, code=409)
        call("POST", "/assistant/cart-confirmation", token=other, data=cart)
    else:
        assert call("PATCH", endpoint, token=admin, data=evidence)["state"] == "verified"
for fulfillment, expected in [("delivery", 29), ("pickup", 0)]:
    quote = call("POST", "/grocery/quotes", token=buyer, data={"items": [{"product_id": near[1], "qty": 1}],
                                                              "fulfillment": fulfillment})
    assert quote["items"][0]["shop_id"] == near[0] and quote["delivery_fee"] == expected
assert database.orders.count_documents({}) == 0
print("PASS Assist authentication and customer isolation, terminal evidence immutability, failed retry, server Cart confirmation, stock/price evidence gate, delivery/pickup, no orders")

from io import BytesIO
from base64 import b64decode
from PIL import Image
from openpyxl import load_workbook
from pypdf import PdfReader
import zxingcpp
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from time import perf_counter
from uuid import uuid4
from zoneinfo import ZoneInfo

from bson import BSON
from pymongo import MongoClient
import requests

API = "http://127.0.0.1:8371/api"
DB = MongoClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")["comein_disposable_family_completion_acceptance_api"]
PREMIUM = "/chand/premium"
BASE = PREMIUM + "/family"

def raw(method, path, token=None, payload=None):
    return requests.request(method, API + path, headers={"Authorization": f"Bearer {token}"} if token else {}, json=payload, timeout=15)

def call(method, path, token=None, payload=None, status=200):
    resp = raw(method, path, token, payload)
    assert resp.status_code == status, (path, resp.status_code, resp.text)
    return resp.json()

def customer():
    email = f"family-{uuid4().hex[:12]}@fixture.example"
    result = call("POST", "/auth/register", payload={"name": "Family fixture", "email": email, "password": uuid4().hex})
    return result["token"], result["user"]["id"], email

admin = call("POST", "/auth/login", payload={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]})["token"]
a, b, c, d = [customer() for _ in range(4)]

def grant(person, status="active"):
    call("PUT", PREMIUM + "/test-entitlements/" + person[1], admin, {"status": status})

call("GET", BASE, status=401)
call("POST", BASE, a[0], {"name": "Three accounts"}, 403)
for person in (a, b, c, d):
    grant(person)
call("POST", BASE, a[0], {"name": " "}, 422)
family = call("POST", BASE, a[0], {"name": "Three accounts"}, 201)
assert family["member_limit"] == 3 and family["sharing_since"] is None
call("POST", BASE, a[0], {"name": "Duplicate"}, 409)

def invite(person):
    return call("POST", BASE + "/invitations", a[0], {"email": person[2]}, 201)

declined = invite(d)
call("POST", BASE + "/reject", d[0], {"code": declined["code"]})
call("POST", BASE + "/invitation-preview", d[0], {"code": declined["code"]}, 404)
assert call("GET", BASE, d[0]) is None
expired = invite(d)
DB.chand_premium_families.update_one({"invitations.id": expired["id"]}, {"$set": {"invitations.$.expires_at": datetime.now(timezone.utc) - timedelta(seconds=3)}})
call("POST", BASE + "/invitation-preview", d[0], {"code": expired["code"]}, 404)
revoked = invite(d)
call("DELETE", BASE + "/invitations/" + revoked["id"], a[0])
call("POST", BASE + "/invitation-preview", d[0], {"code": revoked["code"]}, 404)
future_email = f"late-{uuid4().hex[:12]}@fixture.example"
unclaimed = call("POST", BASE + "/invitations", a[0], {"email": future_email}, 201)
late = call("POST", "/auth/register", payload={"name": "Late registration", "email": future_email, "password": uuid4().hex})
grant((late["token"], late["user"]["id"]))
call("POST", BASE + "/invitation-preview", late["token"], {"code": unclaimed["code"]}, 404)
call("DELETE", BASE + "/invitations/" + unclaimed["id"], a[0])
first = invite(b)
assert zxingcpp.read_barcode(Image.open(BytesIO(b64decode(first["qr_png"])))).text == first["code"]
call("POST", BASE + "/invitations", a[0], {"email": b[2]}, 409)
call("POST", BASE + "/invitation-preview", d[0], {"code": first["code"]}, 404)
assert call("POST", BASE + "/invitation-preview", b[0], {"code": first["code"]})["name"] == "Three accounts"
assert call("GET", BASE, b[0]) is None
opt = {"code": first["code"], "share_totals": True, "sharing_terms_version": 1}
with ThreadPoolExecutor(2) as pool:
    outcomes = sorted(pool.map(lambda _: raw("POST", BASE + "/join", b[0], opt).status_code, range(2)))
assert outcomes[0] == 200 and outcomes[1] in {404, 409}, outcomes
call("POST", BASE + "/join", b[0], opt, 404)
second = invite(c)
call("POST", BASE + "/join", c[0], {**opt, "code": second["code"], "share_totals": False})
call("POST", BASE + "/invitations", a[0], {"email": d[2]}, 409)
call("POST", BASE + "/invitations", b[0], {"email": d[2]}, 403)
call("POST", BASE, d[0], {"name": "Separate family"}, 201)
assert call("GET", BASE, d[0])["name"] == "Separate family"
members = call("GET", BASE, a[0])["members"]
assert len(members) == 3 and all(set(row) == {"id", "role", "joined_at"} for row in members)
call("PUT", BASE + "/category-consent", c[0], {"enabled": True}, 409)
call("PUT", BASE + "/preferences", a[0], {"share_totals": True, "use_shared_list": True})
call("PUT", BASE + "/category-consent", a[0], {"enabled": True})
call("PUT", BASE + "/product-consent", c[0], {"enabled": True}, 409)
call("PUT", BASE + "/product-consent", a[0], {"enabled": True})
product_id = str(DB.products.insert_one({"name": "Family Rice fixture"}).inserted_id)

call("PUT", BASE + "/preferences", b[0], {"share_totals": True, "use_shared_list": True, "role": "admin"}, 422)

now = datetime.now(timezone.utc) + timedelta(seconds=1)
month = now.astimezone(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m")

def cash(person, amount, status="delivered", moment=now):
    order = DB.orders.insert_one({"customer_id": person[1], "total": amount, "status": status,
           "payment_method": "cod", "payment_status": "cash_collected",
           "delivery_fee": 0, "items": [{"price": amount, "qty": 1, "category_id": "grains", "product_id": product_id, "name": "=Fixture Rice"}],
           "cash_collection_confirmed_at": moment, "cash_collection_confirmed_by": "fixture-operator"}).inserted_id
    DB.financial_audit.insert_one({"action": "manual_cash_collection_confirmed", "order_id": str(order), "order_kind": "grocery",
        "actor_id": "fixture-operator", "created_at": moment, "order_total_at_confirmation": amount})
    return order

cash(a, 100)
cash(a, 999, "cancelled")
cash(a, 99, moment=now - timedelta(days=35))
cash(c, 999)
order = DB.orders.insert_one({"customer_id": b[1], "total": 50, "status": "delivered", "paid_at": now,
    "payment_method": "online_razorpay", "payment_status": "paid"}).inserted_id
capture = DB.grocery_payments.insert_one({"customer_id": b[1], "order_id": str(order), "amount": 50, "status": "paid", "currency": "INR",
    "gateway": "razorpay", "gateway_order_id": uuid4().hex, "gateway_payment_id": uuid4().hex}).inserted_id
call("GET", f"/orders/{order}", a[0], status=403)
call("GET", f"/orders/{order}/tracking", a[0], status=403)
assert call("GET", "/auth/me", a[0])["email"] == a[2]
DB.orders.insert_one({"customer_id": b[1], "total": 800, "status": "delivered", "paid_at": now,
    "payment_method": "online_razorpay", "payment_status": "failed"})
fully_refunded = DB.orders.insert_one({"customer_id": b[1], "total": 60, "status": "delivered", "paid_at": now,
    "payment_method": "online_razorpay", "payment_status": "paid", "refunded_amount_paise": 6000}).inserted_id
DB.grocery_payments.insert_one({"customer_id": b[1], "order_id": str(fully_refunded), "amount": 60,
    "status": "paid", "currency": "INR", "gateway": "razorpay", "gateway_order_id": uuid4().hex,
    "gateway_payment_id": uuid4().hex, "provider_refunds": {"full": {"id": "full", "status": "processed", "amount": 6000}},
    "refunded_amount_paise": 6000, "refund_status": "refunded"})
report_path = BASE + "/reports/" + month
budget_path = BASE + "/budgets/" + month
call("PUT", budget_path, b[0], {"amount_paise": 25000}, 403)
call("PUT", budget_path, a[0], {"amount_paise": 25000})
start = perf_counter()
first_report = call("GET", report_path, b[0])
report_ms = round((perf_counter() - start) * 1000, 2)
assert first_report["supported_spending_paise"] == 15000 and first_report["remaining_paise"] == 10000
assert sorted(row["supported_spending_paise"] for row in first_report["members"]) == [5000, 10000]
assert first_report["category_paise"] == {"grains": 10000} and first_report["unattributed_paise"] == 5000
assert first_report["previous_month"] is None
assert all("category_paise" not in member for member in first_report["members"])
assert first_report["offline_shop_mode_paise"] is None
assert first_report["products"] == [{"product_id": product_id, "category": "grains", "name": "=Fixture Rice",
                                      "amount_paise": 10000, "previous_paise": None}]
assert call("GET", report_path + "?category=wrong", b[0])["products"] == []
assert call("GET", report_path + f"?category=grains&product_id={product_id}", b[0])["products"] == first_report["products"]
export_path = report_path + "/export/"
assert raw("GET", export_path + "pdf").status_code == 401
pdf = raw("GET", export_path + "pdf", a[0])
assert pdf.ok and pdf.headers["Cache-Control"] == "private, no-store"
pdf_text = " ".join(page.extract_text() for page in PdfReader(BytesIO(pdf.content)).pages)
assert "150.00" in pdf_text and "Fixture Rice" in pdf_text and b[1] not in pdf_text
xlsx = raw("GET", export_path + "xlsx", b[0])
assert xlsx.ok
sheet = load_workbook(BytesIO(xlsx.content)).active
assert any(row[2] == 15000 for row in sheet.values)
assert any(cell.value == "=Fixture Rice (grains)" and cell.data_type == "s" for row in sheet for cell in row)
other_sheet = load_workbook(BytesIO(raw("GET", export_path + "xlsx", d[0]).content)).active
assert all("Fixture Rice" not in str(row) for row in other_sheet.values)

assert first_report["supported_refunds_paise"] == 6000
threshold = BASE + "/budget-alert-threshold"
notice = BASE + "/budget-alert-preference"
call("PUT", threshold, b[0], {"percent": 50}, 403)
call("PUT", threshold, a[0], {"percent": 101}, 422)
call("PUT", threshold, a[0], {"percent": 55})
call("PUT", notice, a[0], {"enabled": True})
with ThreadPoolExecutor(2) as pool:
    assert all(resp.ok for resp in pool.map(lambda _: raw("GET", report_path, a[0]), range(2)))
notice_query = {"kind": "chand_family_budget", "user_id": {"$in": [a[1], b[1], c[1]]}}
assert DB.notifications.count_documents(notice_query) == 1
stored_notice = DB.notifications.find_one(notice_query)
assert stored_notice["user_id"] == a[1]
assert stored_notice["channel"] == "in_app" and not stored_notice["read"]
notice_id = str(stored_notice["_id"])
assert any(row["kind"] == "chand_family_budget" for row in
           call("GET", "/notifications/mine", a[0])["items"])
assert not any(row["kind"] == "chand_family_budget" for row in
               call("GET", "/notifications/mine", b[0])["items"])
call("POST", f"/notifications/{notice_id}/read", b[0], status=404)
call("POST", f"/notifications/{notice_id}/read", a[0])
assert DB.notifications.find_one(notice_query)["read"]

call("PUT", budget_path, a[0], {"amount_paise": 12000})
assert call("GET", report_path, a[0])["over_budget"]
call("PUT", budget_path, a[0], {"amount_paise": 25000})
assert call("GET", report_path, d[0])["supported_spending_paise"] == 0
DB.grocery_payments.update_one({"_id": capture}, {"$set": {
    "provider_refunds": {"partial": {"id": "partial", "status": "processed", "amount": 2000}},
    "refunded_amount_paise": 2000, "refund_status": "partially_refunded"}})
DB.orders.update_one({"_id": order}, {"$set": {"refunded_amount_paise": 2000}})
after = call("GET", report_path, a[0])
assert after["supported_spending_paise"] == 13000 and after["remaining_paise"] == 12000
assert "gateway_payment_id" not in str(after) and b[1] not in str(after)
assert after["supported_refunds_paise"] == 8000 and after["unattributed_paise"] == 3000
assert DB.notifications.count_documents(notice_query) == 1
assert after["product_unattributed_paise"] == 3000
call("PUT", BASE + "/category-consent", a[0], {"enabled": False})
revoked_categories = call("GET", report_path, b[0])
assert revoked_categories["category_paise"] == {} and revoked_categories["unattributed_paise"] == 13000
assert revoked_categories["products"] == []
assert "Fixture Rice" not in str(list(load_workbook(BytesIO(raw("GET", export_path + "xlsx", b[0]).content)).active.values))
call("PUT", BASE + "/category-consent", a[0], {"enabled": True})
call("PUT", BASE + "/product-consent", a[0], {"enabled": True})
local = now.astimezone(ZoneInfo("Asia/Kolkata"))
previous = local.replace(day=1, hour=0, minute=0, second=0, microsecond=0) - timedelta(hours=1)
DB.chand_premium_families.update_one({"members.user_id": a[1]},
    {"$set": {"members.$.sharing_since": previous - timedelta(days=1),
               "members.$.category_since": previous - timedelta(days=1), "members.$.product_since": previous - timedelta(days=1)}})
cash(a, 70, moment=previous)
comparison = call("GET", report_path, a[0])
assert comparison["previous_month"] == {"month": previous.strftime("%Y-%m"), "supported_spending_paise": 7000}
assert comparison["supported_spending_paise"] == 13000
assert comparison["products"][0]["previous_paise"] == 7000
snapshot = call("POST", PREMIUM + "/conversations", b[0], {
    "revision": 0, "title": "Private note", "messages": [{"role": "user", "text": "Never share"}]}, 201)
call("GET", PREMIUM + "/conversations/" + snapshot["conversation_id"], a[0], status=404)

rev = call("GET", BASE, a[0])["revision"]
start = perf_counter()
item = call("POST", BASE + "/items", a[0], {"label": "Rice", "quantity": 1, "revision": rev}, 201)
list_ms = round((perf_counter() - start) * 1000, 2)
rev = call("GET", BASE, b[0])["revision"]
p = BASE + "/items/" + item["id"]
with ThreadPoolExecutor(2) as pool:
    outcomes = sorted(pool.map(lambda t: raw("PUT", p, t, {"label": "Rice", "quantity": 2, "revision": rev}).status_code, [a[0], b[0]]))
assert outcomes == [200, 409], outcomes
rev = call("GET", BASE, a[0])["revision"]
call("PUT", p, d[0], {"label": "Rice", "quantity": 20, "revision": call("GET", BASE, d[0])["revision"]}, 404)
call("DELETE", p + f"?revision={rev}", a[0])
assert call("GET", BASE, a[0])["items"] == []
call("PUT", BASE + "/settings", b[0], {"shared_list_enabled": False}, 403)
call("PUT", BASE + "/preferences", c[0], {"share_totals": False, "use_shared_list": False})
disabled = call("GET", BASE, c[0])
assert disabled["items"] is None
call("POST", BASE + "/items", c[0], {"label": "Rice", "quantity": 1, "revision": disabled["revision"]}, 403)
call("PUT", BASE + "/settings", a[0], {"shared_list_enabled": False})
assert call("GET", BASE, b[0])["items"] is None
call("PUT", BASE + "/settings", a[0], {"shared_list_enabled": True})
call("DELETE", BASE + "/membership", a[0], status=409)
grant(b, "expired")
call("GET", report_path, b[0], status=403)
call("POST", BASE + "/withdraw-sharing", b[0])
assert call("GET", report_path, a[0])["supported_spending_paise"] == 10000
call("DELETE", BASE + "/membership", b[0])
grant(b)
assert call("GET", BASE, b[0]) is None
assert call("GET", PREMIUM + "/conversations/" + snapshot["conversation_id"], b[0])["title"] == "Private note"
c_member = call("GET", BASE, c[0])["me"]
call("DELETE", BASE + "/members/" + c_member, a[0])
assert call("GET", BASE, c[0]) is None
assert DB.orders.find_one({"_id": order}) is not None
doc = DB.chand_premium_families.find_one({"members.user_id": a[1]})
assert {"consent_withdrawn", "removed", "left", "joined", "item_edited"} <= {row["action"] for row in doc["audit"]}
print(f"PASS three accounts, bound/late-registration/expired/revoked/replayed invites, concurrent membership and list changes, roles, owned chat, consent withdrawal and leave, totals ₹150→₹130→₹100, persisted source records, separately consented category totals, unallocated amounts, refunds, prior month and budget threshold, decoded QR payload, authorized PDF/XLSX, literal spreadsheet labels, and deduplicated in-app notices. Local report {report_ms} ms, list write {list_ms} ms, example family BSON {len(BSON.encode(doc))} bytes, PDF {len(pdf.content)} bytes, XLSX {len(xlsx.content)} bytes.")

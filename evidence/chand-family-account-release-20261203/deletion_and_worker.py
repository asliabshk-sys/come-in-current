"""Disposable API/MongoDB scenario for the actual background worker and deletion routes."""
from datetime import datetime, timedelta, timezone
import os
from time import monotonic, sleep
from uuid import uuid4
from zoneinfo import ZoneInfo

from bson import ObjectId
from pymongo import MongoClient
import requests

API = "http://127.0.0.1:8364/api"
BASE = "/chand/premium/family"
db = MongoClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")["comein_disposable_family_completion_release_api"]
start = datetime.now(timezone.utc)
month = start.astimezone(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m")


def call(method, path, token=None, body=None, expected=200):
    response = requests.request(method, API + path, json=body, timeout=20,
                                headers={"Authorization": f"Bearer {token}"} if token else {})
    assert response.status_code == expected, (path, response.status_code, response.text)
    return response.json()


admin = call("POST", "/auth/login", body={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]})["token"]


def customer():
    credentials = {"email": f'{uuid4().hex}@fixture.example', "password": uuid4().hex}
    response = call("POST", "/auth/register", body={**credentials, "name": "Deletion fixture"})
    uid = response["user"]["id"]
    call("PUT", f"/chand/premium/test-entitlements/{uid}", admin, {"status": "active"})
    return response["token"], uid, credentials


leader, successor, member, outsider = [customer() for _ in range(4)]


def invite(actor, target):
    return call("POST", BASE + "/invitations", actor[0], {"email": target[2]["email"]}, 201)


def join(actor, target, sharing):
    token = invite(actor, target)["code"]
    call("POST", BASE + "/join", target[0], {"code": token, "share_totals": sharing, "sharing_terms_version": 1})


def request_deletion(actor, scope, disposition, successor_id=None, expected=202, password=None):
    return call("POST", BASE + "/deletion-requests", actor[0], {
        "scope": scope, "disposition": disposition, "successor": successor_id,
        "password": actor[2]["password"] if password is None else password,
    }, expected)


call("GET", BASE + "/deletion-options", expected=401)
call("GET", BASE + "/deletion-options", admin, expected=403)
call("POST", BASE, leader[0], {"name": "Deletion and delivery fixture"}, 201)
join(leader, successor, True)
join(leader, member, True)
call("POST", BASE, outsider[0], {"name": "External inviter"}, 201)
incoming = invite(outsider, member)
other_invite = invite(leader, outsider)

# Guarantee a second concurrently valid token even when login occurs in the same second.
sleep(1.1)
second_token = call("POST", "/auth/login", body=member[2])["token"]
assert second_token != member[0]
assert call("GET", "/auth/me", second_token)["id"] == member[1]
call("PUT", BASE + f"/budgets/{month}", leader[0], {"amount_paise": 10000})
call("PUT", BASE + "/budget-alert-threshold", leader[0], {"percent": 75})
call("PUT", BASE + "/budget-alert-preference", successor[0], {"enabled": True})
notice = {"kind": "chand_family_budget", "user_id": successor[1]}
assert db.notifications.count_documents(notice) == 0

settled_at = datetime.now(timezone.utc) + timedelta(seconds=1)
order = db.orders.insert_one({"customer_id": member[1], "total": 80, "status": "delivered",
    "payment_method": "cod", "payment_status": "cash_collected",
    "cash_collection_confirmed_at": settled_at, "cash_collection_confirmed_by": "fixture-operator"}).inserted_id
db.financial_audit.insert_one({"action": "manual_cash_collection_confirmed", "order_id": str(order),
    "order_kind": "grocery", "actor_id": "fixture-operator", "created_at": settled_at,
    "order_total_at_confirmation": 80})
deadline = monotonic() + 12
while monotonic() < deadline and not db.notifications.find_one(notice):
    sleep(0.2)
assert db.notifications.count_documents(notice) == 1
sleep(2)
assert db.notifications.count_documents(notice) == 1
assert any(row["kind"] == "chand_family_budget" for row in call("GET", "/notifications/mine", successor[0])["items"])
assert not any(row["kind"] == "chand_family_budget" for row in call("GET", "/notifications/mine", member[0])["items"])

assert not call("GET", BASE + "/deletion-options", member[0])["is_admin"]
request_deletion(member, "family", "close", expected=409)
request_deletion(member, "account", "leave", expected=403, password="wrong-fixture-password")
reset = db.password_resets.insert_one({"user_id": member[1], "token_hash": uuid4().hex,
                                     "expires_at": start + timedelta(hours=1), "used": False}).inserted_id
assert request_deletion(member, "account", "leave") == {"status": "retention_review_pending", "sessions_revoked": True}
for token in (member[0], second_token):
    call("GET", "/auth/me", token, expected=401)
    call("GET", "/notifications/mine", token, expected=401)
assert "pending retention review" in call("POST", "/auth/login", body=member[2], expected=403)["detail"]
assert db.password_resets.find_one({"_id": reset}) is None
assert db.users.find_one({"_id": ObjectId(member[1])})["deletion_requested_at"]
assert db.orders.find_one({"_id": order}) and db.financial_audit.find_one({"order_id": str(order)})
assert not db.chand_premium_families.find_one({"invitations.id": incoming["id"]})
assert call("GET", BASE + f"/reports/{month}", successor[0])["supported_spending_paise"] == 0

options = call("GET", BASE + "/deletion-options", leader[0])
assert options["is_admin"] and len(options["successors"]) == 1
request_deletion(leader, "account", "leave", expected=409)
request_deletion(leader, "account", "transfer", uuid4().hex, expected=409)
assert call("GET", "/auth/me", leader[0])["id"] == leader[1]
assert request_deletion(leader, "account", "transfer", options["successors"][0])["status"] == "retention_review_pending"
call("GET", "/auth/me", leader[0], expected=401)
assert call("GET", BASE, successor[0])["is_admin"]
assert not db.chand_premium_families.find_one({"invitations.id": other_invite["id"]})

assert request_deletion(successor, "family", "close")["status"] == "family_closed"
call("GET", "/auth/me", successor[0], expected=401)
fresh = call("POST", "/auth/login", body=successor[2])["token"]
assert call("GET", BASE, fresh) is None
closed = db.chand_premium_families.find_one({"name": "Deletion and delivery fixture", "status": "closed"})
assert closed["budgets"][month] == 10000
assert closed["members"][0]["user_id"] == successor[1] and not closed["invitations"]
assert db.chand_family_deletion_requests.count_documents({"family_id": closed["_id"]}) == 3
assert {"family_deletion_requested", "account_deletion_requested"} <= {event["action"] for event in closed["audit"]}
assert call("GET", "/auth/me", outsider[0])["id"] == outsider[1]
print("PASS background crossing without report access, opt-in and deduplication, two revoked sessions, reset revocation, role/password and rollback guards, incoming/outgoing revocation, ownership transfer, family-only closure, fresh personal login and retained financial/audit records")

"""Coupon-only Chromium flow against a disposable Mongo database."""
import json
import os
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright
from pymongo import MongoClient

assert os.environ["DB_NAME"] == "comein_disposable_coupon28_browser"
db = MongoClient("mongodb://127.0.0.1:27018/?replicaSet=rs0")[os.environ["DB_NAME"]]
now = datetime.now(timezone.utc)
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    admin = browser.new_page()
    admin.route("https://**", lambda route: route.abort())
    admin.goto("http://127.0.0.1:8294/auth?next=" + quote("/admin", safe=""))
    admin.get_by_test_id("auth-email").fill(os.environ["COMEIN_TEST_ADMIN_EMAIL"])
    admin.get_by_test_id("auth-password").fill(os.environ["COMEIN_TEST_ADMIN_PASSWORD"])
    admin.get_by_test_id("auth-submit").click()
    admin.get_by_test_id("admin-tab-support").click()
    admin.get_by_text("Open promotion drafts", exact=True).click()
    label = "Browser funded coupon " + uuid4().hex[:8]
    draft = {"name": label, "kind": "campaign", "starts_at": now.isoformat(),
             "expires_at": (now + timedelta(days=1)).isoformat(), "budget_paise": 10000,
             "max_benefit_paise": 1000, "customer_budget_paise": 1000, "min_order_paise": 0,
             "max_redemptions": 10, "per_customer_limit": 1, "funding_reference": "Fixture",
             "eligibility": "Signed-in customers", "terms": "Cash only", "cancellation_terms": "Release on unpaid cancellation",
             "refund_terms": "No cash refund", "discount_model": "fixed", "fixed_discount_paise": 100,
             "funding_allocation_basis_points": {"come_in": 10000}}
    admin.get_by_label("Promotion draft JSON").fill(json.dumps(draft))
    admin.get_by_text("Save promotion draft", exact=True).click()
    admin.get_by_text(f"Edit coupon draft {label}", exact=True).click()
    revised_label = f"{label} revised"
    draft["name"] = revised_label
    admin.get_by_label("Promotion draft JSON").fill(json.dumps(draft))
    admin.get_by_label("Coupon draft revision reason").fill("Fixture revision before publication")
    admin.get_by_text("Save coupon draft revision", exact=True).click()
    expect(admin.get_by_text(f"Activate Grocery coupon for {label}", exact=True)).to_have_count(0)
    prior = db.financial_policy_drafts.find_one({"name": label})
    assert prior["superseded_by"] and db.financial_policy_drafts.find_one({"_id": prior["superseded_by"]})["name"] == revised_label
    print("PASS Admin revises an unpublished draft while retaining its predecessor")
    button = admin.get_by_text(f"Activate Grocery coupon for {revised_label}", exact=True)
    expect(button).to_be_visible()
    code = "TEST" + uuid4().hex[:8].upper()
    admin.get_by_label("Grocery coupon activation JSON").fill(json.dumps({
        "code": code, "customer_scope": "all_signed_in", "release_unpaid_cancellation": True,
    }))
    button.click()
    expect(admin.get_by_text(f"Grocery cash coupon {code} active.", exact=True)).to_be_visible()
    assert db.financial_policy_drafts.find_one({"_id": f"coupon:{code}"})["redemptions"] == 0
    print("PASS Admin activated a Grocery coupon with no budget spent on activation.")
    admin.get_by_text("Load coupon campaigns", exact=True).click()
    admin.get_by_label("Coupon campaign change reason").fill("Fixture audit pause")
    admin.get_by_text(f"Set {code} paused", exact=True).click()
    expect(admin.get_by_text(f"{code} · paused", exact=False)).to_be_visible()
    assert db.financial_policy_drafts.find_one({"_id": f"coupon:{code}"})["status"] == "paused"
    print("PASS Admin pauses an existing coupon and the campaign remains persisted.")
    admin.get_by_text(f"Reconcile {code}", exact=True).click()
    expect(admin.get_by_text(f"{code}: balanced", exact=False)).to_be_visible()
    print("PASS Admin reconciles campaign budget, order receipts and audit totals.")
    browser.close()

import os
import subprocess
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

WEB = "http://127.0.0.1:8331"
API = "http://127.0.0.1:8330/api"
subprocess.run(["docker", "exec", "comein-coupon-campaign-mongo", "mongosh", "--quiet", "--port", "27018",
    "comein_disposable_chand_premium", "--eval",
    "const shop=db.shops.findOneAndUpdate({name:'Premium Fixture Shop'},{$set:{status:'approved'}},{upsert:true,returnDocument:'after'});"
    "db.products.updateOne({shop_id:String(shop._id),name:'Sugar'},{$set:{brand:'Fixture',unit:'1 kg',stock:10,"
    "available:true,category_id:'grocery',price:22}},{upsert:true});"], check=True, capture_output=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    email = f"browser-{uuid4().hex[:12]}@fixture.example"
    password = uuid4().hex
    page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    result = page.request.post(API + "/auth/register", data={"name": "Premium Fixture", "email": email, "password": password})
    assert result.ok
    customer_id = result.json()["user"]["id"]
    admin = page.request.post(API + "/auth/login", data={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]})
    assert admin.ok
    assert page.request.put(API + f"/chand/premium/test-entitlements/{customer_id}",
        headers={"Authorization": "Bearer " + admin.json()["token"]}, data={"status": "active"}).ok

    def login(p):
        p.goto(WEB + "/auth")
        p.get_by_test_id("auth-email").fill(email)
        p.get_by_test_id("auth-password").fill(password)
        p.get_by_test_id("auth-submit").click()
        expect(p.get_by_test_id("auth-submit")).to_have_count(0)
        p.goto(WEB + "/chand-ai")

    def open_premium(p):
        p.locator('[aria-label="और विकल्प"]').click()
        p.get_by_text("Chand Premium · Private history", exact=True).click()
        expect(p.get_by_text("Save current conversation", exact=True)).to_be_visible()

    login(page)
    page.get_by_test_id("chand-message-input").fill("I need one kilo sugar Premium Fixture Shop")
    page.get_by_test_id("chand-send").click()
    page.get_by_text("Add this quantity to list", exact=True).click()
    expect(page.get_by_test_id("chand-budget-plan")).to_contain_text("Sugar")
    open_premium(page)
    page.get_by_text("Save current conversation", exact=True).click()
    expect(page.get_by_text("Conversation saved to your account.", exact=True)).to_be_visible()
    page.get_by_test_id("chand-premium-budget").fill("250")
    page.get_by_text("Save budget", exact=True).click()
    expect(page.get_by_test_id("chand-premium-spending")).to_contain_text("Remaining for supported purchases ₹250.00")
    page.close()

    fresh = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    login(fresh)
    open_premium(fresh)
    fresh.get_by_text("Open I need one kilo sugar Premium Fixture Shop", exact=False).click()
    expect(fresh.get_by_test_id("chand-message-user")).to_contain_text("I need one kilo sugar")
    expect(fresh.get_by_test_id("chand-budget-plan")).to_contain_text("Sugar")
    fresh.get_by_test_id("chand-message-input").fill("पूरी लिस्ट दिखाओ")
    fresh.get_by_test_id("chand-send").click()
    expect(fresh.get_by_test_id("chand-message-assistant").last).to_contain_text("Your shopping list is shown below")
    fresh.get_by_text("Save current conversation", exact=True).click()
    expect(fresh.get_by_text("Conversation saved to your account.", exact=True)).to_be_visible()
    expect(fresh.get_by_text("Open I need one kilo sugar Premium Fixture Shop", exact=False)).to_have_count(1)

    fresh.get_by_text("View budget", exact=True).click()
    expect(fresh.get_by_test_id("chand-premium-budget")).to_have_value("250.00")
    fresh.get_by_text("Delete saved copy", exact=True).click()
    fresh.get_by_text("Confirm deletion", exact=True).click()
    expect(fresh.get_by_text("No saved conversations yet.", exact=True)).to_be_visible()
    browser.close()
    print("PASS account save, fresh browser login, saved messages and shopping list restore and continuation, monthly budget persistence, explicit deletion")

import os
from uuid import uuid4
from playwright.sync_api import expect, sync_playwright

API = "http://127.0.0.1:8364/api"
WEB = "http://127.0.0.1:8365"

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    view = {"width": 390, "height": 844}
    a = browser.new_page(viewport=view)
    b = browser.new_page(viewport=view)
    admin = a.request.post(API + "/auth/login", data={"email": os.environ["ADMIN_EMAIL"], "password": os.environ["ADMIN_PASSWORD"]})
    assert admin.ok
    auth = {"Authorization": "Bearer " + admin.json()["token"]}

    def create(page):
        email, password = f"{uuid4().hex[:12]}@fixture.example", uuid4().hex
        response = page.request.post(API + "/auth/register", data={"name": "Family browser fixture", "email": email, "password": password})
        assert response.ok
        uid = response.json()["user"]["id"]
        assert page.request.put(API + "/chand/premium/test-entitlements/" + uid, headers=auth, data={"status": "active"}).ok
        login(page, email, password)
        return email, password

    def login(page, email, password):
        page.goto(WEB + "/auth")
        page.get_by_test_id("auth-email").fill(email)
        page.get_by_test_id("auth-password").fill(password)
        page.get_by_test_id("auth-submit").click()
        expect(page.get_by_test_id("auth-submit")).to_have_count(0)
        page.goto(WEB + "/chand-ai")

    def open_family(page):
        page.locator('[aria-label="और विकल्प"]').click()
        page.get_by_text("Chand Premium · Private history", exact=True).click()
        panel = page.get_by_test_id("chand-family")
        panel.get_by_role("button", name="Load family", exact=True).click()
        return panel

    a_credentials = create(a)
    b_credentials = create(b)
    p = open_family(a)
    q = open_family(b)
    p.get_by_label("Family name").fill("Browser family")
    p.get_by_role("button", name="Create family", exact=True).click()
    p.get_by_label("Invitee account email").fill(b_credentials[0])
    p.get_by_role("button", name="Create invitation", exact=True).click()
    code = p.get_by_test_id("family-invitation-code")
    expect(code).to_be_visible()
    expect(p.get_by_role("img", name="Private invitation QR", exact=True)).to_be_visible()
    q.get_by_label("Invitation code").fill(code.inner_text())
    q.get_by_role("button", name="Review invitation", exact=True).click()
    expect(q).to_contain_text("Chats, profile, individual orders and payment details stay private")
    q.get_by_role("button", name="Join without sharing totals", exact=True).click()
    expect(q).to_contain_text("Your monthly totals are private.")
    q.get_by_role("button", name="Allow monthly totals sharing").click()
    expect(q).to_contain_text("Your monthly totals are shared.")
    q.get_by_role("button", name="Share future category totals", exact=True).click()
    expect(q.get_by_role("button", name="Withdraw category sharing", exact=True)).to_be_visible()
    q.get_by_role("button", name="Share future product totals", exact=True).click()
    expect(q.get_by_role("button", name="Withdraw product sharing", exact=True)).to_be_visible()
    q.get_by_role("button", name="Withdraw category sharing", exact=True).click()
    expect(q.get_by_role("button", name="Share future category totals", exact=True)).to_be_visible()
    q.get_by_label("Shared item name").fill("Rice")
    q.get_by_label("Shared item quantity").fill("2")
    q.get_by_role("button", name="Add shared item", exact=True).click()
    expect(q).to_contain_text("Rice × 2")
    a.close()
    fresh = browser.new_page(viewport=view)
    login(fresh, *a_credentials)
    p = open_family(fresh)
    expect(p).to_contain_text("Browser family · 2/6")
    expect(p).to_contain_text("Rice × 2")
    p.get_by_label("Family budget in rupees").fill("250")
    p.get_by_role("button", name="Save family budget", exact=True).click()
    expect(p).to_contain_text("Family budget saved.")
    p.get_by_role("button", name="View family spending", exact=True).click()
    expect(p).to_contain_text("Remaining for supported purchases ₹250.00")
    for name, extension in [("Download PDF", ".pdf"), ("Download Excel", ".xlsx")]:
        with fresh.expect_download() as downloaded:
            p.get_by_role("button", name=name, exact=True).click()
        assert downloaded.value.suggested_filename.endswith(extension)
        assert downloaded.value.path().stat().st_size > 0
    p.get_by_label("Budget notice threshold percentage").fill("80")
    p.get_by_role("button", name="Save budget notice threshold", exact=True).click()
    expect(p).to_contain_text("Budget threshold saved.")
    p.get_by_role("button", name="Enable my budget notices", exact=True).click()
    expect(p.get_by_role("button", name="Disable my budget notices", exact=True)).to_be_visible()
    fresh.get_by_role("tab").filter(has_text="Cart").click()
    expect(fresh.get_by_text("Your cart is empty", exact=False)).to_be_visible()
    q.get_by_role("button", name="Withdraw spending consent", exact=True).click()
    expect(q).to_contain_text("Your monthly totals are private.")
    q.get_by_role("button", name="Leave family", exact=True).click()
    q.get_by_role("button", name="Confirm leaving", exact=True).click()
    expect(q.get_by_role("button", name="Create family", exact=True)).to_be_visible()
    fresh.goto(WEB + "/chand-ai")
    p = open_family(fresh)
    p.get_by_role("button", name="Review deletion options", exact=True).click()
    p.get_by_role("button", name="Close family only", exact=True).click()
    expect(p).to_contain_text("All your active sessions will be signed out.")
    p.get_by_label("Current password to confirm deletion").fill(a_credentials[1])
    p.get_by_role("button", name="Confirm deletion request", exact=True).click()
    expect(p).to_contain_text("Family closed. Sign in again to use your personal account.")
    p.get_by_role("button", name="Done", exact=True).click()
    login(fresh, *a_credentials)
    p = open_family(fresh)
    expect(p.get_by_role("button", name="Create family", exact=True)).to_be_visible()
    browser.close()
    print("PASS Chromium 390×844 create, bound invite preview, optional consent and category opt-in/withdrawal, shared list, fresh-login persistence, budget/report, PDF and XLSX downloads, QR display, product consent and notice preferences, empty Cart, withdrawal and leave, confirmed closure and personal sign-in")

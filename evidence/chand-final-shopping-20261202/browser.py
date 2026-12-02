import subprocess
from uuid import uuid4
from playwright.sync_api import expect, sync_playwright

WEB = "http://127.0.0.1:8325"
def mongo(source):
    subprocess.run(["docker", "exec", "comein-coupon-campaign-mongo", "mongosh", "--quiet", "--port", "27018",
                    "comein_disposable_chand_final", "--eval", source], check=True, capture_output=True)

mongo("""const shop = db.shops.findOne({name:'Chand Near Shop'});
for (const [name, unit, price, brand] of [['Salt','1 kg',10,'Chand QA'],['Cooking oil','1 L',30,'Chand QA'],['Sugar','500 g',12,'Chand Alternative']]) {
db.products.updateOne({name,unit,brand},{$set:{name,unit,price,brand,available:true,stock:20,
shop_id:String(shop._id),category_id:'grocery'}},{upsert:true}); }""")

def sign_up(page):
    page.goto(WEB + "/auth")
    page.get_by_test_id("auth-switch-mode").click()
    page.get_by_test_id("auth-name").fill("Chand QA")
    page.get_by_test_id("auth-email").fill(f"tester-{uuid4().hex[:10]}@fixture.example")
    page.get_by_test_id("auth-password").fill("DisposableTest2026")
    page.get_by_test_id("auth-submit").click()
    expect(page.get_by_test_id("auth-submit")).to_have_count(0)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    sign_up(page)
    page.goto(WEB + "/chand-ai")
    field = page.get_by_test_id("chand-message-input")
    def send(text):
        field.fill(text)
        page.get_by_test_id("chand-send").click()
    expect(page.get_by_test_id("chand-original-logo")).to_be_visible()
    send("मुझे घर का राशन चाहिए")
    expect(page.get_by_test_id("chand-message-assistant").last).to_contain_text("कौन-कौन")
    send("मुझे एक किलो चीनी चाहिए Chand Near Shop")
    plan = page.get_by_test_id("chand-budget-plan")
    expect(plan).to_contain_text("Sugar")
    send("दो पैकेट नमक और एक लीटर तेल जोड़ो")
    expect(plan).to_contain_text("Cooking oil")
    expect(plan).to_contain_text("₹10.00 × 2")
    send("नमक की quantity दो से तीन कर दो")
    expect(plan).to_contain_text("₹10.00 × 3")
    page.reload()
    expect(plan).to_contain_text("₹10.00 × 3")
    expect(plan).to_contain_text("Cooking oil")
    send("उसकी quantity तीन से दो कर दो")
    expect(plan).to_contain_text("₹10.00 × 2")
    send("सबसे सस्ता एक किलो चीनी किस दुकान में है?")
    expect(page.get_by_test_id("chand-comparison")).to_contain_text("Chand Far Shop · ₹20.00")
    original = "const shop=db.shops.findOne({name:'Chand Near Shop'}); db.products.updateOne({shop_id:String(shop._id),brand:'Chand QA',name:'Sugar'}, "
    mongo(original + "{$set:{stock:0}});")
    try:
        page.get_by_test_id("chand-plan-transfer-cart").click()
        alternative = page.get_by_test_id("chand-alternatives")
        expect(alternative).to_contain_text("Same amount difference: ₹2.00")
        alternative.get_by_text("Keep original list").click()
        expect(plan).to_contain_text("₹22.00")
        page.get_by_test_id("chand-plan-transfer-cart").click()
        alternative.get_by_text("Sugar · Chand Alternative · Chand Near Shop", exact=True).locator("..").get_by_text("Confirm replacement in shopping list").click()
        expect(plan).to_contain_text("₹12.00 × 2")
        expect(plan).to_contain_text("Cooking oil")
        page.get_by_role("tab").filter(has_text="Cart").click()
        expect(page.get_by_text("Your cart is empty", exact=False)).to_be_visible()
        page.get_by_test_id("tab-chand-ai").click()
        page.get_by_test_id("chand-plan-transfer-cart").click()
        expect(plan).to_have_count(0)
        page.get_by_role("tab").filter(has_text="Cart").click()
        expect(page.get_by_text("Sugar", exact=True)).to_be_visible()
        expect(page.get_by_text("Cooking oil", exact=True)).to_be_visible()
    finally:
        mongo(original + "{$set:{stock:5}});")
    second = browser.new_page(viewport={"width": 390, "height": 844})
    sign_up(second)
    second.goto(WEB + "/chand-ai")
    expect(second.get_by_test_id("chand-welcome")).to_be_visible()
    expect(second.get_by_test_id("chand-budget-plan")).to_have_count(0)
    for width, height in [(320, 568), (430, 932)]:
        responsive = browser.new_page(viewport={"width": width, "height": height}, is_mobile=True, has_touch=True)
        responsive.goto(WEB + "/chand-ai")
        expect(responsive.get_by_test_id("chand-header-mascot")).to_be_visible()
        composer = responsive.get_by_test_id("chand-message-input")
        composer.fill("सबसे सस्ता एक किलो चीनी किस दुकान में है?")
        responsive.get_by_test_id("chand-send").click()
        expect(responsive.get_by_test_id("chand-comparison")).to_contain_text("Chand Far Shop · ₹20.00")
        box = composer.bounding_box()
        assert box["y"] + box["height"] <= height
        responsive.close()
        print(f"PASS responsive comparison and composer at {width}×{height}")
    browser.close()
    print("PASS clarification, multi-turn add and correction, reload and reference, comparison, out-of-stock alternative, decline/approve, confirmed Cart and fresh customer isolation")

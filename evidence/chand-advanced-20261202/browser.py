import subprocess

from playwright.sync_api import expect, sync_playwright

WEB = "http://127.0.0.1:8321"
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for width, height in [(320, 568), (390, 844), (430, 932)]:
        page = browser.new_page(viewport={"width": width, "height": height}, is_mobile=True, has_touch=True)
        page.goto(WEB + "/chand-ai")
        expect(page.get_by_test_id("chand-original-logo")).to_be_visible()
        expect(page.get_by_test_id("chand-header-mascot")).to_be_visible()
        expect(page.get_by_test_id("chand-welcome")).to_contain_text("नमस्ते")
        field = page.get_by_test_id("chand-message-input")
        expect(page.get_by_test_id("chand-send")).to_be_disabled()
        field.fill("सबसे सस्ता एक किलो चीनी किस दुकान में है?")
        page.get_by_test_id("chand-send").click()
        comparison = page.get_by_test_id("chand-comparison")
        expect(comparison).to_have_count(1)
        text = comparison.inner_text()
        assert text.index("Chand Far Shop · ₹20.00") < text.index("Chand Near Shop · ₹22.00")
        assert text.count("Lowest listed price") == 2
        assert "Listed price not shop-verified" in text
        assert field.bounding_box()["y"] + field.bounding_box()["height"] <= height
        if width == 390:
            page.screenshot(path="/workspace/chand-advanced-comparison.png")
            # Filter to the individual shop card by selecting its visible button through sibling text.
            comparison.get_by_text("Choose this shop", exact=True).nth(2).click()
            plan = page.get_by_test_id("chand-budget-plan")
            expect(plan).to_contain_text("₹22.00")
            page.get_by_role("tab").filter(has_text="Cart").click()
            expect(page.get_by_text("Your cart is empty", exact=False)).to_be_visible()
            page.get_by_test_id("tab-chand-ai").click()
            def set_price(price):
                subprocess.run(["docker", "exec", "comein-coupon-campaign-mongo", "mongosh", "--quiet",
                                "--port", "27018", "comein_disposable_chand_advanced", "--eval",
                                "const shop=db.shops.findOne({name:'Chand Near Shop'});"
                                f"db.products.updateOne({{shop_id:String(shop._id),brand:'Chand QA'}},{{$set:{{price:{price}}}}});"],
                               check=True, capture_output=True)

            set_price(24)
            try:
                page.get_by_test_id("chand-plan-transfer-cart").click()
                expect(plan).to_contain_text("Catalog prices changed")
                expect(plan).to_contain_text("₹24.00")
                page.get_by_role("tab").filter(has_text="Cart").click()
                expect(page.get_by_text("Your cart is empty", exact=False)).to_be_visible()
                page.get_by_test_id("tab-chand-ai").click()
                page.get_by_test_id("chand-plan-transfer-cart").click()
                expect(plan).to_have_count(0)
            finally:
                set_price(22)
            page.get_by_role("tab").filter(has_text="Cart").click()
            expect(page.get_by_text("Sugar", exact=True)).to_be_visible()
            expect(page.get_by_text("Chand Near Shop", exact=False).first).to_be_visible()
            page.get_by_test_id("tab-chand-ai").click()
            field.fill("₹ 50 में एक किलो चीनी की shopping list बनाओ")
            page.get_by_test_id("chand-send").click()
            expect(page.get_by_test_id("chand-budget-plan")).to_contain_text("₹20.00")
            field.fill("remove one packet sugar")
            page.get_by_test_id("chand-send").click()
            expect(page.get_by_test_id("chand-budget-plan")).to_have_count(0)
            print("PASS non-lowest shop selection, price change reconfirmation, Cart after confirmation, budget list and text removal")

        print(f"PASS {width}×{height}: branding, multilingual catalogue query, ranked comparison, ties and composer")
        page.close()
    browser.close()

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8317"
SELECTOR = "http://127.0.0.1:8316/api/assistant/context"

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    for width, height in [(320, 568), (390, 844), (430, 932)]:
        context = browser.new_context(viewport={"width": width, "height": height}, is_mobile=True, has_touch=True)
        page = context.new_page()
        page.set_default_timeout(7000)
        page.goto(BASE)
        chand_tab = page.get_by_test_id("tab-chand-ai")
        expect(chand_tab).to_be_visible()
        tabs = page.get_by_role("tab")
        expect(tabs).to_have_count(6)
        assert [tab.split("\n")[-1] for tab in tabs.all_inner_texts()] == [
            "Home", "Categories", "Search", "Cart", "Chand AI", "Account"
        ], tabs.all_inner_texts()
        bounds = [tab.bounding_box() for tab in tabs.all()]
        assert all(0 <= box["x"] < box["x"] + box["width"] <= width + 1 for box in bounds), bounds
        assert all(previous["x"] + previous["width"] <= following["x"] + 1
                   for previous, following in zip(bounds, bounds[1:])), bounds
        for label, path in [("Categories", "/categories"), ("Search", "/search"), ("Cart", "/cart"),
                            ("Account", "/account"), ("Home", "/")]:
            tabs.filter(has_text=label).click()
            expect(page).to_have_url(BASE + path)
        chand_tab.click()
        expect(page).to_have_url(BASE + "/chand-ai")
        expect(page.get_by_test_id("chand-welcome")).to_contain_text("यहाँ आप टेक्स्ट करके अपनी जरूरत बता सकते हैं।")
        expect(page.get_by_test_id("chand-options-panel")).to_have_count(0)
        expect(page.get_by_test_id("chand-send")).to_be_disabled()
        if width == 390:
            page.screenshot(path="/workspace/chand-ui-welcome.png")
        page.get_by_test_id("chand-options").click()
        expect(page.get_by_test_id("chand-options-panel")).to_be_visible()
        for index in range(5):
            expect(page.get_by_test_id(f"chand-option-{index}")).to_be_visible()
        for code, placeholder in [("en", "Type here…"), ("hinglish", "Yahaan type karein…"),
                                  ("pa", "ਇੱਥੇ ਲਿਖੋ…"), ("hi", "यहाँ टेक्स्ट करें…")]:
            chip = page.get_by_test_id(f"chand-language-{code}")
            chip.click()
            expect(chip).to_have_attribute("aria-checked", "true")
            expect(page.get_by_test_id("chand-message-input")).to_have_attribute("placeholder", placeholder)
        if width == 390:
            page.screenshot(path="/workspace/chand-ui-options.png")
        page.get_by_role("button", name="बंद करें").click()
        expect(page.get_by_test_id("chand-options-panel")).to_have_count(0)
        composer = page.get_by_test_id("chand-message-input").bounding_box()
        assert composer["y"] + composer["height"] <= height, composer
        page.get_by_test_id("chand-back").click()
        expect(page).to_have_url(BASE + "/")
        print(f"PASS {width}×{height}: six tabs in order, five existing routes, Chand entry and back, Hindi welcome, options and all four languages")
        if width == 390:
            chand_tab.click()
            page.get_by_test_id("chand-options").click()
            page.get_by_test_id("chand-language-en").click()
            page.reload()
            expect(page.get_by_test_id("chand-message-input")).to_have_attribute("placeholder", "Type here…")
            page.get_by_test_id("chand-options").click()
            page.get_by_test_id("chand-option-0").click()
            expect(page.get_by_test_id("chand-message-input")).to_have_value("Check stock and price for: ")
            page.get_by_test_id("chand-message-input").fill("Check stock and price for rice")
            with page.expect_response(lambda response: response.url == SELECTOR and response.request.method == "POST") as hit:
                page.get_by_test_id("chand-send").click()
            assert hit.value.ok, hit.value.status
            assert hit.value.request.post_data_json["language"] == "en"
            expect(page.get_by_test_id("chand-message-user")).to_have_count(1)
            expect(page.get_by_test_id("chand-message-assistant")).to_have_count(1)
            expect(page.get_by_test_id("chand-product-recommendations")).to_contain_text("Chand fixture rice")
            page.get_by_test_id("chand-product-recommendations").get_by_text("Add to budget list").click()
            page.get_by_test_id("chand-options").click()
            page.get_by_test_id("chand-option-4").click()
            page.get_by_text("Save list", exact=True).click()
            expect(page.get_by_text("List saved.", exact=True)).to_be_visible()
            page.route(SELECTOR, lambda route: route.abort())
            page.get_by_test_id("chand-message-input").fill("मुझे चावल के विकल्प बताएं। " * 10)
            page.get_by_test_id("chand-send").click()
            expect(page.get_by_test_id("chand-retry")).to_be_visible()
            expect(page.get_by_test_id("chand-message-assistant")).to_have_count(1)
            page.unroute(SELECTOR)
            page.get_by_test_id("chand-retry").click()
            expect(page.get_by_test_id("chand-message-assistant")).to_have_count(2)
            expect(page.get_by_test_id("chand-message-user")).to_have_count(2)
            page.reload()
            page.get_by_test_id("chand-options").click()
            page.get_by_test_id("chand-option-4").click()
            page.get_by_text("Open saved list", exact=True).click()
            expect(page.get_by_test_id("chand-budget-plan")).to_contain_text("Chand fixture rice")
            print("PASS language and list persisted after reload, options populated draft, real local text API, long Hindi input and retry without duplicate messages")
        context.close()
    browser.close()

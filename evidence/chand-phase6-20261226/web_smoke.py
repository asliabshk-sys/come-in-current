"""Chromium from exported Web assets; every request intercepted, no backend/provider calls."""
from pathlib import Path
from urllib.parse import urlparse, unquote
import mimetypes
from playwright.sync_api import sync_playwright

root=Path("recovered/frontend/dist").resolve()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=str(Path("phase6-browser/chromium").resolve()),headless=True,args=["--disable-gpu", "--disable-dev-shm-usage"])
    context=browser.new_context(viewport={"width":390,"height":844}, locale="en-IN")
    page=context.new_page()
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    def respond(route):
        url=urlparse(route.request.url)
        if url.netloc not in {"fixture.test","127.0.0.1:8766"}:
            route.abort()
            return
        if url.path.startswith("/api/"):
            if route.request.method=="OPTIONS":
                route.fulfill(status=204,headers={"Access-Control-Allow-Origin":"*"})
                return
            if url.path.endswith("/assistant/context"):
                route.fulfill(headers={"Access-Control-Allow-Origin":"*"},json={"source":"live_database","language":"en","query":"fixture","categories":[],"products":[],"shops":[],"restaurants":[],"restaurant_menu_items":[],"home_services":[],"counts":{},"notice":"Synthetic fixture only","ai_provider":"not_configured","answer":None})
            elif url.path.endswith("/auth/me"): route.fulfill(status=401,headers={"Access-Control-Allow-Origin":"*"},json={"detail":"Synthetic unauthenticated"})
            else: route.fulfill(headers={"Access-Control-Allow-Origin":"*"},json=[])
            return
        path=(root/unquote(url.path.lstrip("/"))).resolve()
        if not path.is_relative_to(root): route.abort(); return
        if not path.is_file():
            if path.suffix: route.fulfill(status=404,body="Not found"); return
            path=root/"index.html"
        route.fulfill(path=str(path),content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")
    page.route("**/*",respond)
    page.goto("http://fixture.test/chand-ai",wait_until="domcontentloaded")
    page.get_by_test_id("chand-original-logo").wait_for(timeout=20000)
    assert page.get_by_test_id("chand-header-mascot").is_visible()
    assert page.get_by_test_id("chand-message-input").is_visible()
    print("PASS exported Web route, text composer, original logo and mascot")
    page.get_by_test_id("chand-options").click()
    for code in ("en","hi","hinglish","pa"):
        chip=page.get_by_test_id("chand-language-"+code)
        chip.click()
        assert chip.get_attribute("aria-checked") == "true"
    print("PASS four Web language selectors")
    page.get_by_test_id("chand-options").click()
    page.get_by_test_id("chand-message-input").fill("ਅਣਜਾਣ ਚੀਜ਼")
    page.get_by_test_id("chand-send").click()
    page.get_by_test_id("chand-message-assistant").first.wait_for(timeout=10000)
    print("PASS text-only request, synthetic provider-unconfigured response")
    page.reload(wait_until="domcontentloaded")
    page.get_by_test_id("chand-options").wait_for(timeout=20000)
    page.get_by_test_id("chand-options").click()
    assert page.get_by_test_id("chand-language-pa").get_attribute("aria-checked")=="true"
    print("PASS Web language persistence after page reload")
    print("Page errors:",len(errors))
    assert not errors, errors
    browser.close()

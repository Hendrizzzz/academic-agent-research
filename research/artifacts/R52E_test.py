"""Deterministic UI smoke/falsification checks for R52E offline synthetic prototype.
Run: python R52E_test.py (requires local Chromium + Python Playwright).
This is not a user study, LMS integration test, security audit, or screen-reader evaluation.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(__file__).with_name("R52E_prototype.html")
assert html.exists(), html

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1365, "height": 930}, device_scale_factor=1)
    page.set_content(html.read_text(encoding="utf-8"))
    assert page.title().startswith("The Margin")
    assert page.get_by_text("Offline synthetic demo", exact=False).count() == 1
    assert page.locator("#tasks button").count() == 5
    assert "no 'all clear'" in page.locator(".sources").inner_text().lower().replace("“", "'").replace("”", "'")
    assert page.locator("#safe-label").inner_text() == "Teacher wording to verify"
    assert page.locator("#detail-heading").inner_text() == "An essay without an assignment card"
    page.get_by_role("button", name="Mark viewed here (not submitted)").click()
    assert "not school completion" in page.locator("#localstate").inner_text()
    page.get_by_role("button", name="Compare all evidence").click()
    assert page.locator("#audit").is_visible()
    assert page.locator("#auditrows tr").count() == 5
    page.locator("#tasks button").nth(2).click()
    assert page.locator("#safe-label").inner_text() == "Status conflict · check detail"
    page.locator("#detail details summary").click()
    assert "not turned in" in page.locator("#evidence-list").inner_text()
    assert "graded" in page.locator("#evidence-list").inner_text()
    page.locator("#tasks button").nth(3).click()
    assert page.locator("#safe-label").inner_text() == "Your receipt not verified"
    assert page.evaluate("R52E_DEMO.isAllClear(R52E_DEMO.cases,[{id:'classwork',state:'checked'},{id:'stream',state:'checked'},{id:'files',state:'denied'}],['classwork','stream','files','forms'])") is False
    assert page.evaluate("R52E_DEMO.isAllClear([], [{id:'classwork',state:'checked'}],['classwork','stream','files'])") is False
    page.screenshot(path=str(html.with_name("R52E_desktop.png")),full_page=True)
    print("PASS: desktop assertions and screenshot")
    mobile=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=1)
    mobile.set_content(html.read_text(encoding="utf-8"))
    assert mobile.locator("#tasks button").count()==5
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    mobile.locator("#tasks button").nth(1).click()
    assert mobile.locator("#safe-label").inner_text() == "Linked source unverified"
    assert mobile.evaluate("R52E_DEMO.isAllClear([], [{id:'classwork',state:'checked'}],[]) ") is False
    assert mobile.evaluate("R52E_DEMO.isAllClear([{outcome:'verified-complete',receipt:'individually-verified'}],[{id:'classwork',state:'checked'},{id:'stream',state:'checked'}],['classwork','stream'])") is True
    mobile.screenshot(path=str(html.with_name("R52E_mobile.png")),full_page=True)
    print("PASS: mobile assertions and screenshot; no horizontal overflow")
    browser.close()

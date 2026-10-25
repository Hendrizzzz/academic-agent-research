"""Optional browser smoke: python research/artifacts/R15E_browser_smoke.py
Requires: pip install playwright ; playwright install chromium.
Uses only synthetic HTML, no school credentials or network.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).parent / "R15E_proof_gate.html").read_text(encoding="utf-8")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1240, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_content(html)
    assert page.locator("#status").text_content() == "Human answer missing"
    page.locator("#human").select_option("yes")
    assert page.locator("#status").text_content() == "Capture gap"
    page.locator("#capture").select_option("yes")
    assert page.locator("#status").text_content() == "Ready for handoff"
    page.locator("#receipt").select_option("confirmed")
    assert page.locator("#status").text_content() == "Delivery verified"
    page.get_by_role("button", name="Weekly participation record").click()
    page.locator("#human").select_option("no")
    assert page.locator("#status").text_content() == "Honest absence path"
    page.get_by_role("button", name="Group slide handoff").click()
    page.locator("#human").select_option("yes")
    page.locator("#receipt").select_option("partner")
    assert page.locator("#status").text_content() == "Team handoff unresolved"
    mobile = browser.new_page(viewport={"width": 390, "height": 844})
    mobile.set_content(html)
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    print("PASS: desktop transitions, nonattendance, team handoff, mobile overflow, no JS exceptions.")
    browser.close()

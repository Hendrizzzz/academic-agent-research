#!/usr/bin/env python3
"""Optional local browser smoke: pip install playwright, provide Chromium; no LMS or network."""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(__file__).with_name("R27E_quietproof.html").read_text(encoding="utf-8")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 900, "height": 950})
    page.set_content(html, wait_until="load")
    assert page.locator("#verdict").inner_text() == "ATTENTION"
    page.get_by_role("button", name="Stream access fails").click()
    assert page.locator("#verdict").inner_text() == "UNCERTAIN"
    page.get_by_role("button", name="Nothing found").click()
    assert "CHECKED SCOPE ONLY" in page.locator("#verdict").inner_text()
    print("PASS: 3 synthetic UI state transitions")
    browser.close()

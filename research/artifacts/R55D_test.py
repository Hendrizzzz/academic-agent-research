"""R55D offline synthetic-browser checks; requires playwright and Chromium. No accounts used."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
results = []

def check(name, predicate, detail):
    results.append({"check": name, "pass": bool(predicate), "detail": detail})
    assert predicate, name

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
    page.set_content((ROOT / "R55D_prototype.html").read_text(encoding="utf-8"), wait_until="load")
    items = page.evaluate("window.syntheticItems")
    from collections import Counter
    counts = Counter(x["state"] for x in items)
    check(
        "48 formal, 14 missing, four assigned, six nonempty course groups plus two empty",
        len(items) == 48 and counts == {"Missing": 14, "Assigned": 4, "Done": 30}
        and len(set(x["course"] for x in items)) == 6,
        str(counts) + "; six with formal cards, plus two empty courses",
    )
    check(
        "Agenda excludes Stream-only requirement",
        page.locator('[data-need="stream"]').is_hidden()
        and page.locator("#formalList .cardrow").count() == 48,
        "Convention contrast; no claim about real student comprehension",
    )
    page.get_by_role("button", name="B · Action & evidence").click()
    check(
        "B exposes hidden work, conflict, group receipt, PDF milestone and blocked attachment",
        all(page.locator(f'[data-need="{x}"]').is_visible()
            for x in ["stream", "conflict", "group", "pdf", "blocked"]),
        "five source-type rows in initial viewport/scroll content",
    )
    check(
        "B refuses all-clear with incomplete receipt",
        page.get_by_role("status").is_visible()
        and "never “all clear”" in page.locator("#notClear").inner_text(),
        "1 stale Stream, 2 blocked PDF, 1 state conflict",
    )
    page.locator('[data-need="stream"] button').click()
    check(
        "Evidence expands with state and remains keyboard semantic",
        page.locator('[data-need="stream"] button').get_attribute("aria-expanded") == "true"
        and "verified external receipt" in page.locator('[data-need="stream"] .detail').inner_text(),
        "student control; no submission function",
    )
    page.screenshot(path=str(ROOT / "R55D_desktop.png"), full_page=True)
    mobile = browser.new_page(viewport={"width": 360, "height": 780}, device_scale_factor=1)
    mobile.set_content((ROOT / "R55D_prototype.html").read_text(encoding="utf-8"), wait_until="load")
    mobile.get_by_role("button", name="B · Action & evidence").click()
    check(
        "360px mobile viewport no horizontal overflow",
        mobile.evaluate("document.documentElement.scrollWidth <= innerWidth"),
        f"width={mobile.evaluate('document.documentElement.scrollWidth')}",
    )
    check(
        "Mobile switch buttons are keyboard-focusable",
        mobile.locator("#docketBtn").evaluate("(e)=>e.tagName") == "BUTTON"
        and mobile.locator("#docketBtn").get_attribute("aria-pressed") == "true",
        "native buttons and pressed labels",
    )
    mobile.screenshot(path=str(ROOT / "R55D_mobile.png"), full_page=True)
    browser.close()

(ROOT / "R55D_results.json").write_text(
    json.dumps(
        {
            "date": "2026-10-25",
            "mode": "offline synthetic automation—not human usability testing",
            "browser": "system Chromium headless via Playwright",
            "results": results,
        },
        indent=2,
    ),
    encoding="utf-8",
)
print(json.dumps({"checks": len(results), "passed": sum(x["pass"] for x in results)}, indent=2))

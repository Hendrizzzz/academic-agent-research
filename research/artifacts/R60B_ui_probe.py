"""R60B offline, invented-HTML regression probe. No LMS authentication or scraping.
Run: python R60B_ui_probe.py
Needs: playwright Python, Chromium executable (set R60B_CHROMIUM if elsewhere).
This tests navigation/locator mechanics, NOT assignment comprehension or real LMS reliability.
"""
import json
import os
from playwright.sync_api import sync_playwright

CHROMIUM = os.environ.get("R60B_CHROMIUM", "/usr/bin/chromium")
RESULTS = []


def record(case, css, semantic, detail):
    RESULTS.append({"case": case, "css_count": css, "semantic_count": semantic, "detail": detail})


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROMIUM, args=["--no-sandbox"])
    page = browser.new_page()
    try:
        # 1. Authored CSS class is changed while user-visible semantics stay the same.
        page.set_content('<main><button class="refactored">Open requirements</button></main>')
        record("class_rename", page.locator("button.legacy-action").count(),
               page.get_by_role("button", name="Open requirements").count(),
               "Semantic name persists after CSS class rename")

        # 2. Author omits the accessible label from an icon-only clickable element.
        page.set_content('<main><a class="legacy-action" href="#guide"><svg aria-hidden="true"><circle r="2"/></svg></a></main>')
        record("unnamed_icon", page.locator("a.legacy-action").count(),
               page.get_by_role("link", name="Open guide").count(),
               "Role/name query cannot find missing author-provided accessible name")

        # 3. Localization breaks exact language-dependent name, not this CSS selector.
        page.set_content('<main><button class="legacy-action">Abrir requisitos</button></main>')
        record("localized_label", page.locator("button.legacy-action").count(),
               page.get_by_role("button", name="Open requirements").count(),
               "Language-dependent role/name query needs multilingual fallback")

        # 4. User action populates a lazily-rendered stream task.
        page.set_content('''<main><button id="expand" onclick="document.getElementById('stream').innerHTML='<a class=&quot;legacy-action&quot; href=&quot;#essay&quot;>Essay due Friday</a>'">Load older posts</button><section id="stream"></section></main>''')
        before_css = page.locator("a.legacy-action").count()
        before_semantic = page.get_by_role("link", name="Essay due Friday").count()
        page.get_by_role("button", name="Load older posts").click()
        after_css = page.locator("a.legacy-action").count()
        after_semantic = page.get_by_role("link", name="Essay due Friday").count()
        record("lazy_before_navigation", before_css, before_semantic, "Both miss post until navigation")
        record("lazy_after_navigation", after_css, after_semantic, "Both see post after explicit navigation")

        # 5. Attached instructions live in cross-document iframe. Must traverse frames.
        page.set_content('''<main><h1>Project</h1><iframe title="Guide preview" srcdoc="<a class='legacy-action' href='#milestone'>Submit draft Nov 20</a>"></iframe></main>''')
        page.frame_locator("iframe").get_by_role("link", name="Submit draft Nov 20").wait_for()
        record("iframe_page_scope", page.locator("a.legacy-action").count(),
               page.get_by_role("link", name="Submit draft Nov 20").count(), "Both page-scoped extractors miss attachment")
        record("iframe_explicit_traversal", page.frame_locator("iframe").locator("a.legacy-action").count(),
               page.frame_locator("iframe").get_by_role("link", name="Submit draft Nov 20").count(),
               "Both work only after frame traversal")

        # 6. Source completeness cannot be inferred from a single successful formal-card scan.
        page.set_content('''<main><section aria-label="Classwork"><article><h2>Formal quiz</h2></article></section><section aria-label="Stream"><p>Also submit a one-page essay Friday via external portal.</p></section></main>''')
        formal_only = page.locator("section[aria-label='Classwork'] article").count()
        streams = page.get_by_role("region", name="Stream").count()
        record("two_source_channels", formal_only, streams, "Nonzero Classwork count says nothing about Stream obligations")
    finally:
        browser.close()

assert [(r["css_count"], r["semantic_count"]) for r in RESULTS] == [
    (0, 1), (1, 0), (1, 0), (0, 0), (1, 1), (0, 0), (1, 1), (1, 1)
]
print(json.dumps({"status": "PASS", "scope": "8 synthetic checks in local Chromium; NOT a real LMS benchmark", "results": RESULTS}, indent=2))

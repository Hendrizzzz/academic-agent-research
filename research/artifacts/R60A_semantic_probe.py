"""R60A: read-only, synthetic browser extraction probe; no LMS traffic or credentials.
Run: python research/artifacts/R60A_semantic_probe.py
Requires: playwright Python and a local Chromium executable; no external web services.
"""
import json
import os
import shutil
import re
from playwright.sync_api import sync_playwright

BASE = '''<!doctype html><html lang="en"><title>Fictional course</title>
<body><nav><button aria-label="Classwork" onclick="show('work')">Classwork</button>
<button aria-label="Stream" onclick="show('stream')">Stream</button></nav>
<main><section id="work"><article class="{css}" id="{id}">
<h2>Lab memo</h2><a href="/assignment/123">Lab memo assignment</a>
<p>Status: Missing</p></article></section>
<section id="stream" hidden><h2>Announcements</h2><p>Submit a one-page essay by Friday.</p></section>
</main><button id="more" onclick="showExtra()"><svg width="12" height="12"><path d="M0 0h1"/></svg></button>
<script>function show(id) {{for (const el of document.querySelectorAll('main > section')) el.hidden = el.id !== id;}}
function showExtra() {{document.querySelector('#stream').insertAdjacentHTML('beforeend', '<p>Next week: project milestone from PDF appendix.</p>');}}
</script></body></html>'''


def check(page, changed=False):
    page.set_content(BASE.format(css='random-a8' if changed else 'random-b7', id='card-NEW' if changed else 'card-001'))
    brittle = page.locator('#card-001').count() == 1
    semantic = page.get_by_role('link', name='Lab memo assignment').count() == 1
    initial_snapshot = page.locator('main').aria_snapshot()
    hidden_initially = 'one-page essay' not in initial_snapshot
    page.get_by_role('button', name='Stream').click()
    stream = page.get_by_text(re.compile('one-page essay')).is_visible()
    unnamed = page.locator('#more').get_attribute('aria-label') is None
    visible_status = page.get_by_text('Status: Missing', exact=True).count() == 1
    page.locator('#more').click()
    extra = page.get_by_text(re.compile('project milestone')).count() == 1
    return dict(brittle_selector=brittle, semantic_role_link=semantic,
                stream_absent_from_initial_snapshot=hidden_initially,
                stream_after_navigation=stream, unlabeled_icon=unnamed,
                work_status_dom_present=visible_status,
                lazy_content_after_click=extra)


def run():
    with sync_playwright() as p:
        executable = os.environ.get('R60A_CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
        browser = p.chromium.launch(headless=True, executable_path=executable, args=['--no-sandbox'])
        page = browser.new_page()
        initial, changed = check(page), check(page, changed=True)
        assert initial['brittle_selector'] and not changed['brittle_selector']
        assert initial['semantic_role_link'] and changed['semantic_role_link']
        assert initial['stream_absent_from_initial_snapshot'] and changed['stream_absent_from_initial_snapshot']
        assert initial['stream_after_navigation'] and changed['stream_after_navigation']
        assert initial['unlabeled_icon'] and changed['unlabeled_icon']
        assert initial['lazy_content_after_click'] and changed['lazy_content_after_click']
        # Separately mocked API/detail conflict: not a live Classroom query.
        api = {'assignment_id': '123', 'state': 'TURNED_IN'}
        ui = {'assignment_id': '123', 'state': 'Missing'}
        discrepancy = api['state'].lower() != ui['state'].lower()
        assert discrepancy
        print(json.dumps({'fixture_original': initial, 'fixture_rerender': changed,
                          'api_ui_status_conflict_detected': discrepancy,
                          'tests': '7 assertions passed', 'scope': 'synthetic local Chromium only'}, indent=2))
        browser.close()

if __name__ == '__main__':
    run()

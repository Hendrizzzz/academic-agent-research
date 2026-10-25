"""R07E synthetic UX preflight. Uses installed Playwright Python and Chromium; no school browser."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).parent
checks = 0

def check(actual, expected, note):
    global checks
    assert actual == expected, f'{note}: expected {expected!r} got {actual!r}'
    checks += 1

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', headless=True, args=['--no-sandbox','--disable-dev-shm-usage'])
    page = browser.new_page(viewport={'width':1180,'height':860})
    page.set_content((root/'R07E_scope_dock.html').read_text(encoding='utf-8'), wait_until='load')
    check(page.title(),'R07E · Evidence Dock (synthetic prototype)','opened HTML in real Chromium')
    check(page.locator('article.task').count(),4,'four exceptions surfaced')
    check(page.get_by_text('Stream-only writing task').count(),1,'Stream-only task surfaced')
    check(page.locator('#readiness').inner_text(),'INCOMPLETE · 1 source(s) unverified','external unknown blocks all clear')
    page.get_by_role('button',name='Block PDF preview').click()
    check(page.locator('#coverage-label').text_content(),'3/5 checked','blocked source counts')
    check(page.locator('#readiness').inner_text().startswith('INCOMPLETE'),True,'blocked source prevents green')
    check('source unreadable' in page.locator('#tasks').text_content(),True,'unreadable material shown')
    page.get_by_role('button',name='Grant one 45-second scan lease').click()
    check(page.get_by_role('button',name='Revoke lease').is_enabled(),True,'lease can be revoked')
    page.keyboard.press('Escape')
    check(page.get_by_role('button',name='Revoke lease').is_disabled(),True,'Escape revokes')
    page.get_by_role('button',name='Switch to wrong account').click()
    check(page.locator('#readiness').inner_text().startswith('STOP'),True,'identity drift blocks scans')
    check(page.get_by_role('button',name='Grant one 45-second scan lease').is_disabled(),True,'wrong identity disables control')
    check('not declared missing' in page.locator('#tasks').text_content(),True,'contradiction stays unresolved')
    check('never auto-complete' in page.locator('#tasks').text_content(),True,'no submission claims')
    page.get_by_role('button',name='Restore fixture').click()
    check(page.locator('#coverage-label').text_content(),'4/5 checked','recovery does not verify external destination')
    check(page.locator('[role=status][aria-live=polite]').count()>=2,True,'status announcement semantics')
    page.screenshot(path=str(root/'R07E_scope_dock.png'),full_page=True)
    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'),True,'no desktop horizontal overflow')
    page.set_viewport_size({'width':375,'height':850})
    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'),True,'no mobile horizontal overflow')
    browser.close()
print(f'PASS {checks} assertions on synthetic HTML in Chromium; screenshot captured')

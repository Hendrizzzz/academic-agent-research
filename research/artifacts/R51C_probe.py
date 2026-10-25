from pathlib import Path
from playwright.sync_api import sync_playwright

HTML_TEXT = Path('/mnt/data/R51C_companion_prototype.html').read_text(encoding='utf-8')

def visible(page, selector):
    return page.locator(selector).is_visible()

def run():
    results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
        for name, viewport in [('desktop', {'width': 1280,'height':800}), ('phone', {'width':390,'height':844})]:
            page=browser.new_page(viewport=viewport)
            page.set_content(HTML_TEXT, wait_until='domcontentloaded')
            buttons=page.locator('button:visible')
            min_h=min(buttons.nth(i).bounding_box()['height'] for i in range(buttons.count()))
            metrics={
                'viewport': name,
                'visible_buttons': buttons.count(),
                'min_visible_button_height_px': round(min_h,1),
                'sidebar_visible': visible(page,'.sidebar'),
                'right_panel_visible': visible(page,'.right'),
                'mobile_bar_visible': visible(page,'.mobile-bar'),
                'coverage_gap_visible': page.get_by_text('One linked attachment is unresolved').count() + page.get_by_text('One attachment body could not be resolved').count() > 0,
                'direct_submit_control_present': page.get_by_role('button', name='Submit').count() > 0,
            }
            page.get_by_role('button', name='Approve preparation').click()
            metrics['approval_keeps_submission_blocked'] = 'Submission remains blocked' in page.locator('#decision').inner_text()
            results.append(metrics)
            page.close()
        browser.close()
    for r in results:
        print(r)
    assert all(r['min_visible_button_height_px'] >= 44 for r in results)
    assert all(r['coverage_gap_visible'] for r in results)
    assert all(not r['direct_submit_control_present'] for r in results)
    assert all(r['approval_keeps_submission_blocked'] for r in results)
    phone=next(r for r in results if r['viewport']=='phone')
    desktop=next(r for r in results if r['viewport']=='desktop')
    assert phone['mobile_bar_visible'] and not phone['sidebar_visible'] and not phone['right_panel_visible']
    assert desktop['sidebar_visible'] and desktop['right_panel_visible'] and not desktop['mobile_bar_visible']
    print('PASS: responsive evidence/approval invariants hold in synthetic desktop + phone viewports')

if __name__ == '__main__': run()

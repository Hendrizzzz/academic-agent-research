"""NIN04 reproducible browser microbench; not a human usability study.
Run from repository root:
python research/prototypes/NIN04-benchmark.py --html research/prototypes/NIN04-relay.html --out research/prototypes/NIN04-measurements.json
Requires playwright package and installed Chromium at /usr/bin/chromium; no network.
"""
import argparse
import json
import statistics
from pathlib import Path
from time import perf_counter
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('--html', default=str(Path(__file__).with_name('relay.html')))
parser.add_argument('--out', default=str(Path(__file__).with_name('measurements.json')))
args=parser.parse_args()

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium', headless=True, args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844}, device_scale_factor=1)
    html=Path(args.html).read_text()
    results=[]
    def setup():
        page.goto('about:blank'); page.set_content(html, wait_until='load')
        page.evaluate('''() => {window.__friction={clicks:0, keydowns:0, typed:0};
          document.addEventListener('click',()=>window.__friction.clicks++,true);
          document.addEventListener('keydown',e=>{window.__friction.keydowns++;if(e.key.length===1)window.__friction.typed++},true);
        }''')
    def measure(case, action, assertion):
        setup()
        t0=perf_counter()
        action()
        assertion()
        elapsed_ms=round((perf_counter()-t0)*1000,1)
        counts=page.evaluate('window.__friction')
        results.append({'case':case,'clicks':counts['clicks'],'keydowns':counts['keydowns'],'typed_keys':counts['typed'],'elapsed_automation_ms':elapsed_ms,'passed':True})
    measure('discover_next_from_open',lambda:None,lambda:page.get_by_role('heading',name='Write the lab summary').wait_for())
    measure('begin_work',lambda:page.get_by_role('button',name='Start 10 minutes').click(),lambda:page.get_by_text('A 10-minute intention').wait_for())
    def progress():
        page.get_by_role('button',name='Start 10 minutes').click();page.get_by_role('button',name='I made progress').click()
    measure('record_progress',progress,lambda:page.get_by_text('Progress noted locally.').wait_for())
    def locate_gap():
        page.get_by_role('button',name='Check for missing work').click()
    measure('discover_unlisted_deadline',locate_gap,lambda:page.get_by_text('Literature reflection · syllabus note').wait_for())
    def inspect_conflict():
        page.get_by_role('button',name='Check for missing work').click()
        page.get_by_text('Essay draft · syllabus Tue / announcement Wed').wait_for()
        page.locator('#allTasks .entry').nth(3).get_by_role('button',name='Focus').click()
    measure('focus_date_conflict',inspect_conflict,lambda:page.get_by_role('heading',name='Essay draft submission').wait_for())
    def capture_note():
        page.keyboard.press('/')
        page.locator('#captureText').fill('Chem lab: confirm deadline')  # paste/fill is not simulated typing
        page.keyboard.press('Enter')
    measure('capture_with_paste',capture_note,lambda:page.get_by_text('Local note saved.').wait_for())
    def verified_complete():
        page.get_by_role('button',name='Record outcome').click()
        assert page.get_by_role('button',name='Record verified submission').is_disabled()
        page.get_by_label('I checked my actual submission receipt').check()
        page.get_by_role('button',name='Record verified submission').click()
    measure('record_verified_submission',verified_complete,lambda:page.get_by_text('Self-reported receipt check recorded').wait_for())
    def reject_false_submit():
        page.get_by_role('button',name='Record outcome').click()
        assert page.get_by_role('button',name='Record verified submission').is_disabled()
        page.get_by_role('button',name='Cancel').click()
        assert page.get_by_role('heading',name='Write the lab summary').is_visible()
    measure('blocked_unconfirmed_submission',reject_false_submit,lambda:None)
    result={'method':'Automated Playwright in headless Chromium, viewport 390x844, with local HTML injected into about:blank per case. Counts are observed DOM clicks/keydowns, not human performance. Each case begins at the resting card and excludes app-launch time. Note text was filled programmatically (paste-equivalent); its entry cost is excluded. Elapsed times are automation execution durations, not human task times.',
      'cases':results,'median_clicks':statistics.median(r['clicks'] for r in results),'median_automation_ms':statistics.median(r['elapsed_automation_ms'] for r in results)}
    widths=[]
    for width in [320,390]:
        page.set_viewport_size({'width':width,'height':844})
        page.goto('about:blank'); page.set_content(html, wait_until='load')
        d=page.evaluate('''() => ({scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth, tooSmall: [...document.querySelectorAll('button')].filter(b => { const r=b.getBoundingClientRect(); return b.getClientRects().length>0 && (r.width<24||r.height<24) }).map(b=>b.id)})''')
        widths.append({'width_css_px':width,'horizontal_overflow':d['scrollWidth']>d['clientWidth'],'buttons_under_24px':d['tooSmall']})
    result['responsive_checks']=widths
    print(json.dumps(result,indent=2))
    Path(args.out).write_text(json.dumps(result,indent=2)+'\n')
    page.goto('about:blank'); page.set_content(html, wait_until='load')
    page.screenshot(path=str(Path(args.out).with_name('preview.png')),full_page=True)
    browser.close()

from pathlib import Path
from playwright.sync_api import sync_playwright
import json, time, re
ROOT=Path(__file__).parent
FIX=json.loads((ROOT/'R52D_fixture.json').read_text())
BASE=(ROOT/'R52D_prototypes.html').read_text()
variants=['mosaic','focus','horizon']
critical=set(FIX['critical_signals'])
needle="const qs=new URLSearchParams(location.search); const variant=qs.get('variant')||'horizon';"
viewports={'desktop':{'width':1365,'height':768},'mobile':{'width':390,'height':844}}
log=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for label,vp in viewports.items():
        for v in variants:
            page=browser.new_page(viewport=vp)
            html=BASE.replace(needle, f"const variant='{v}';")
            page.set_content(html, wait_until='load'); page.wait_for_timeout(50)
            visible=[]
            for el in page.locator('[data-task]').all():
                box=el.bounding_box()
                if box and box['y'] < vp['height'] and box['y']+box['height'] > 0:
                    visible.append(el.get_attribute('data-task'))
            interactive=page.locator('a,button,[tabindex]:not([tabindex="-1"])')
            small=[]
            for i in range(interactive.count()):
                box=interactive.nth(i).bounding_box()
                if box and (box['width']<24 or box['height']<24): small.append(i)
            h1=page.locator('h1').count(); h2=page.locator('h2').count(); body_text=page.locator('body').inner_text()
            scroll_width=page.evaluate('document.documentElement.scrollWidth')
            signals={s:(s in visible) for s in sorted(critical)}
            if label=='desktop': page.screenshot(path=str(ROOT/f'R52D_{v}.png'),full_page=True)
            log.append({'viewport':label,'variant':v,'critical_visible_above_fold':sum(signals.values()),'critical_total':len(critical),'critical_detail':signals,'task_regions_above_fold':len(set(visible)),'interactive_controls':interactive.count(),'undersized_targets_lt24px':len(small),'single_h1':h1==1,'h2_count':h2,'coverage_receipt_visible':('Coverage receipt' in body_text and page.get_by_text('Coverage receipt').is_visible()) if 'Coverage receipt' in body_text else False,'horizontal_overflow_px':max(0,scroll_width-vp['width'])})
            page.close()
    browser.close()
# Static contrast checks for key text colors on intended backgrounds.
def lum(h):
    vals=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    vals=[c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in vals]
    return .2126*vals[0]+.7152*vals[1]+.0722*vals[2]
def ratio(a,b):
    x,y=sorted([lum(a),lum(b)], reverse=True); return round((x+.05)/(y+.05),2)
contrast={k:ratio(a,b) for k,a,b in [('body','#171817','#fffefa'),('muted','#686b68','#fffefa'),('accent','#304c89','#fffefa'),('warning','#8a4d00','#fffefa'),('danger','#8b1d1d','#fff3f3'),('success','#17613c','#fffefa')]}
out={'investigated_at':'2026-10-25','run_epoch':int(time.time()),'viewports':viewports,'contrast_ratios':contrast,'results':log,'notes':['Automated structural probe only; no human usability study was run.','Critical-signal visibility means the seeded task region intersects the initial viewport; it does not prove comprehension.']}
(ROOT/'R52D_visual_probe_log.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))

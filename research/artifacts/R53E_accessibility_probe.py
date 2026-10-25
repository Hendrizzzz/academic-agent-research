from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import json, sys, os, shutil

HTML = Path(__file__).with_name('R53E_assignment_passport.html').resolve()

def chromium_path():
    explicit=os.environ.get('CHROMIUM_PATH')
    if explicit and Path(explicit).exists(): return explicit
    for name in ('chromium','chromium-browser','google-chrome','google-chrome-stable','brave-browser'):
        found=shutil.which(name)
        if found: return found
    raise RuntimeError('No Chromium-compatible browser found. Set CHROMIUM_PATH.')


def static_checks(path=HTML):
    soup = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    checks = {}
    checks['page_language'] = bool(soup.html and soup.html.get('lang'))
    checks['skip_link'] = bool(soup.select_one('a.skip[href="#tasks"]'))
    checks['live_status'] = bool(soup.select_one('[role="status"][aria-live]'))
    articles = soup.select('article.passport')
    checks['four_seeded_patterns'] = len(articles) == 4
    checks['article_headings'] = all(a.find('h2') for a in articles)
    checks['critical_fields_present'] = all(a.select('[data-critical-value]') for a in articles)
    checks['machine_readable_dates'] = all(t.get('datetime') for t in soup.select('time'))
    checks['native_controls_only'] = not bool(soup.select('[role="button"], [tabindex]:not(#tasks)'))
    checks['reduced_motion_rule'] = 'prefers-reduced-motion' in soup.style.string
    checks['no_color_only_state'] = all(a.select_one('.state') and a.select_one('.state').get_text(' ', strip=True) for a in articles)
    checks['source_notes_disclosed'] = len(soup.select('details.source-wording')) == len(articles)
    return checks


def browser_checks():
    out = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=chromium_path(), args=['--no-sandbox'])
        page = browser.new_page(viewport={'width': 320, 'height': 760}, reduced_motion='reduce')
        page.set_content(HTML.read_text(encoding='utf-8'), wait_until='load')
        out['no_horizontal_overflow_320'] = page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth')
        # Focus order and size for interactive elements reached by Tab.
        expected = page.locator('a.skip, input[name="mode"], details summary').count()
        focus_records=[]
        for _ in range(expected + 2):
            page.keyboard.press('Tab')
            rec = page.evaluate('''() => {
              const e=document.activeElement; if(!e) return null;
              const r=e.getBoundingClientRect();
              return {tag:e.tagName, type:e.getAttribute('type'), text:(e.innerText||e.value||'').trim(), w:r.width, h:r.height, top:r.top, bottom:r.bottom};
            }''')
            if rec: focus_records.append(rec)
        # radio input itself is 20px but the associated label is 44px; WCAG allows an equivalent/label target.
        out['keyboard_reaches_controls'] = any(r['tag']=='INPUT' and r['type']=='radio' for r in focus_records)
        label_sizes = page.locator('.mode-options label').evaluate_all('(els)=>els.map(e=>{const r=e.getBoundingClientRect(); return [r.width,r.height]})')
        out['targets_at_least_24px'] = all(w>=24 and h>=24 for w,h in label_sizes)
        out['targets_prefer_44px'] = all(h>=44 for w,h in label_sizes)
        out['focus_visible_style'] = page.evaluate("getComputedStyle(document.querySelector('.mode-options input'), ':focus-visible').outlineStyle !== 'none'")
        # Plain view must preserve every declared critical token in the rendered card text.
        plain_preserve = page.evaluate('''() => [...document.querySelectorAll('article.passport')].every(a => {
          const text=a.innerText.toLowerCase();
          return a.dataset.critical.split('|').every(tok => text.includes(tok.toLowerCase()));
        })''')
        out['plain_view_preserves_declared_facts'] = plain_preserve
        # Switch to source mode by keyboard-compatible native radio control.
        page.locator('input[value="source"]').check()
        out['mode_change_announced'] = page.locator('#mode-status').inner_text().startswith('Teacher wording')
        out['source_details_available'] = page.locator('details.source-wording').count() == 4
        summary_sizes = page.locator('details summary').evaluate_all('(els)=>els.map(e=>{const r=e.getBoundingClientRect(); return [r.width,r.height]})')
        out['source_targets_at_least_44px'] = all(w>=24 and h>=44 for w,h in summary_sizes)
        # Reduced motion CSS should reduce animation/transition duration.
        durations = page.locator('article.passport').evaluate_all('(els)=>els.map(e=>[getComputedStyle(e).animationDuration,getComputedStyle(e).transitionDuration])')
        out['reduced_motion_honored'] = all(float(ad.rstrip('s')) <= 0.0000011 and float(td.rstrip('s')) <= 0.0000011 for ad,td in durations)
        # Accessibility tree: headings and radio buttons should exist with names.
        cdp = page.context.new_cdp_session(page)
        tree = cdp.send('Accessibility.getFullAXTree')
        nodes = tree.get('nodes', [])
        roles = [(n.get('role') or {}).get('value') for n in nodes]
        out['ax_has_heading'] = 'heading' in roles
        out['ax_named_radios'] = sum(1 for n in nodes if (n.get('role') or {}).get('value')=='radio' and (n.get('name') or {}).get('value')) >= 2
        browser.close()
    return out


def negative_control():
    """Falsify by mutating critical facts/structure; probe should reject it."""
    soup=BeautifulSoup(HTML.read_text(encoding='utf-8'),'html.parser')
    # Drop a prerequisite, strip language, remove status semantics, and force overflow/small controls.
    soup.html.attrs.pop('lang', None)
    stat=soup.select_one('#mode-status'); stat.attrs.pop('role',None); stat.attrs.pop('aria-live',None)
    pdf=soup.select_one('[data-task="pdf-project"]')
    for node in pdf.select('[data-critical-value]'):
        if 'Approval is required before proceeding' in node.get_text(' ',strip=True): node.string='Continue after proposals.'
    soup.style.string += '\n.passport { min-width: 900px; } .mode-options label, details summary { min-height: 18px !important; }'
    tmp=HTML.with_name('R53E_negative_control.html'); tmp.write_text(str(soup), encoding='utf-8')
    s=static_checks(tmp)
    # browser check only facts/overflow/targets for negative control
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True, executable_path=chromium_path(), args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':320,'height':760})
        page.set_content(tmp.read_text(encoding='utf-8'), wait_until='load')
        b={}
        b['no_horizontal_overflow_320']=page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth')
        b['plain_view_preserves_declared_facts']=page.evaluate('''() => [...document.querySelectorAll('article.passport')].every(a => { const text=a.innerText.toLowerCase(); return a.dataset.critical.split('|').every(tok => text.includes(tok.toLowerCase())); })''')
        sizes=page.locator('.mode-options label').evaluate_all('(els)=>els.map(e=>{const r=e.getBoundingClientRect(); return [r.width,r.height]})')
        b['targets_at_least_24px']=all(w>=24 and h>=24 for w,h in sizes)
        browser.close()
    tmp.unlink(missing_ok=True)
    merged={**s, **b}
    failed=[k for k,v in merged.items() if not v]
    return {'failed_checks':failed,'failed_count':len(failed),'checked_count':len(merged)}

if __name__=='__main__':
    positive={**static_checks(), **browser_checks()}
    pos_fail=[k for k,v in positive.items() if not v]
    result={'positive':positive,'positive_failed':pos_fail,'positive_passed':len(positive)-len(pos_fail),'positive_total':len(positive),'negative':negative_control()}
    print(json.dumps(result, indent=2))
    sys.exit(1 if pos_fail else 0)

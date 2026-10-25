from pathlib import Path
import json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent; H=R/'NUX09_prototype.html'; out=[]
def ck(n,v,d=''):
 out.append({'name':n,'pass':bool(v),'detail':d}); assert v,f'{n}: {d}'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox']); pg=b.new_page(viewport={'width':1280,'height':800}); pg.set_content(H.read_text(),wait_until='load')
 ck('document title present',bool(pg.title().strip()),pg.title()); ck('default language set',pg.locator('html').get_attribute('lang')=='en'); ck('single main landmark',pg.locator('main').count()==1); ck('one h1',pg.locator('h1').count()==1); ck('status region exists',pg.locator('[role=status][aria-live=polite]').count()==1); ck('language-of-parts markup present',pg.locator('[lang=fil]').count()>=2,f"count={pg.locator('[lang=fil]').count()}")
 ids=pg.locator('[id]').evaluate_all('(e)=>e.map(x=>x.id)'); ck('no duplicate ids',len(ids)==len(set(ids)),str(ids)); src=pg.locator('.source p[lang=en]').inner_text(); pg.get_by_role('button',name='Filipino').click(); ck('language toggle changes document language',pg.locator('html').get_attribute('lang')=='fil'); ck('language toggle announces change','Filipino' in pg.locator('#announce').inner_text()); ck('authoritative source text preserved',pg.locator('.source p[lang=en]').inner_text()==src)
 s=pg.locator('summary').first; s.focus(); pg.keyboard.press('Enter'); ck('details keyboard-operable',pg.locator('details').first.get_attribute('open') is not None); pg.get_by_role('button',name='English').focus(); ow=pg.get_by_role('button',name='English').evaluate('(e)=>getComputedStyle(e).outlineWidth'); ck('focus indicator at least 3px',float(ow.replace('px',''))>=3,ow)
 for sel in ['button','.action']:
  boxes=pg.locator(sel).evaluate_all('(e)=>e.map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.textContent.trim()]})'); ck(f'{sel} targets >= 44px high',all(x[1]>=44 for x in boxes),str(boxes))
 for w in [320,360,768,1280]:
  pg.set_viewport_size({'width':w,'height':800}); ov=pg.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'); ck(f'no horizontal overflow at {w}px',ov<=1,f'overflow={ov}')
 c=b.new_context(java_script_enabled=False,viewport={'width':360,'height':800}); q=c.new_page(); q.set_content(H.read_text(),wait_until='load'); ck('core brief readable without JS',q.locator('article.card').count()==3); ck('source evidence readable without JS',q.locator('.source p[lang=en]').count()==1); c.close(); b.close()
(R/'NUX09_test_results.json').write_text(json.dumps(out,indent=2)); print(f"{sum(x['pass'] for x in out)}/{len(out)} checks passed")
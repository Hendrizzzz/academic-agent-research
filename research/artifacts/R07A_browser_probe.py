#!/usr/bin/env python3
"""R07A reproducible synthetic browser transport smoke test. No school/network accounts."""
import json, pathlib, re, subprocess, tempfile, time
from playwright.sync_api import sync_playwright

FIXTURES = {
 '/work': '<html><title>Course work</title><article data-origin="card">Assignment: Draft outline. Due: Nov 3.</article></html>',
 '/stream': '<html><title>Stream</title><section data-origin="announcement">Announcement: Write one-page essay. Due: Oct 30.</section></html>',
 '/rubric': '<html><title>Project milestones</title><main data-origin="attachment">Future milestone: prototype review. Due: Nov 14.</main></html>',
}

def audit(page, root):
 output=[]
 for path in ['/work','/stream','/rubric']:
  page.set_content(FIXTURES[path])
  text=page.locator('body').inner_text()
  output.append({'source':path, 'origin':page.locator('[data-origin]').get_attribute('data-origin'), 'due':re.search(r'Due: ([^.]+)',text).group(1)})
 return output

def main():
 result={'date':'2026-10-25','scope':'synthetic 3-page in-memory DOM fixture; headless local Chromium only; no navigation permitted by sandbox','real_student_auth_tested':False}
 with tempfile.TemporaryDirectory(prefix='r07a-') as d:
  root='synthetic fixture served by page.set_content (no navigation)'
  profile=str(pathlib.Path(d)/'persistent')
  with sync_playwright() as p:
   # Transport A: isolated persistent context, two sequential process launches.
   ctx=p.chromium.launch_persistent_context(profile,executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
   page=ctx.new_page()
   result['persistent_first']=audit(page,root)
   ctx.add_cookies([{'name':'r07a','value':'remembered','url':'https://r07a.example.test'}])
   ctx.close()
   ctx=p.chromium.launch_persistent_context(profile,executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
   result['persistence_after_restart']=next((c['value'] for c in ctx.cookies('https://r07a.example.test') if c['name']=='r07a'),None)
   ctx.close()
   # Transport B: attach to separately launched Chromium using CDP over localhost.
   cdp_profile=str(pathlib.Path(d)/'cdp')
   proc=subprocess.Popen(['/usr/bin/chromium','--headless=new','--no-sandbox', '--no-first-run', '--no-default-browser-check', '--remote-debugging-address=127.0.0.1','--remote-debugging-port=0',f'--user-data-dir={cdp_profile}','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   try:
    portfile=pathlib.Path(cdp_profile)/'DevToolsActivePort'
    for _ in range(100):
     if portfile.exists():break
     if proc.poll() is not None:raise RuntimeError('Chromium exited before DevToolsActivePort')
     time.sleep(.1)
    assert portfile.exists(),'DevToolsActivePort missing'
    port=portfile.read_text().splitlines()[0]
    browser=p.chromium.connect_over_cdp(f'http://127.0.0.1:{port}')
    default_ctx=browser.contexts[0]
    result['cdp_attached_contexts']=len(browser.contexts)
    result['cdp_audit']=audit(default_ctx.new_page(),root)
    browser.close()
   finally:
    proc.terminate()
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:proc.kill()
 result['synthetic_paths_all_seen']=len(result['persistent_first'])==len(result['cdp_audit'])==3
 result['passed']=result['synthetic_paths_all_seen'] and result['persistence_after_restart']=='remembered' and result['cdp_attached_contexts']>=1
 print(json.dumps(result,indent=2))
 return 0 if result['passed'] else 1
if __name__=='__main__':raise SystemExit(main())

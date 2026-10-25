#!/usr/bin/env python3
"""NWB02 synthetic public-site extraction tournament. Localhost only; no real LMS or external HTTP.
Requires requests, beautifulsoup4, pypdf, reportlab, playwright, and local Chromium.
python NWB02_extraction_benchmark.py --out NWB02_benchmark_results.json
"""
import argparse, hashlib, io, json, threading, datetime, os, shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
import requests
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright

EXPECTED = {
 'api-1': 'Review research proposal',
 'api-2': 'Submit lab report',
 'rss-1': 'Seminar moved to Friday',
 'html-1': 'Complete worksheet',
 'html-2': 'Read teacher note',
 'js-1': 'Record group consent',
 'pdf-1': 'Draft methods section',
}

def make_pdf():
 buf=io.BytesIO(); p=canvas.Canvas(buf, pagesize=(612,792)); p.drawString(36,750,'Milestone: Draft methods section'); p.save(); return buf.getvalue()
PDF=make_pdf()

class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args): pass
 def do_GET(self):
  path=urlsplit(self.path).path
  status, typ, payload, extra = 200,'text/plain; charset=utf-8',b'',{}
  if path=='/robots.txt':
   payload=b'User-agent: *\nDisallow: /private\n'
  elif path=='/api':
   typ='application/json'; page=parse_qs(urlsplit(self.path).query).get('page',['1'])[0]
   if page=='1': data={'items':[{'id':'api-1','title':EXPECTED['api-1']}], 'next':'/api?page=2'}
   else: data={'items':[{'id':'api-2','title':EXPECTED['api-2']}], 'next':None}
   payload=json.dumps(data).encode()
  elif path=='/feed.xml':
   typ='application/rss+xml'; payload=b'<rss><channel><item><guid>rss-1</guid><title>Seminar moved to Friday</title></item></channel></rss>'
  elif path=='/static.html':
   typ='text/html'; payload=b'<html><body><aside>Upgrade your dashboard</aside><main><article data-task="html-1"><h2>Complete worksheet</h2></article><section data-task="html-2"><h2>Read teacher note</h2></section></main></body></html>'
  elif path=='/dynamic.html':
   typ='text/html'; payload=b'<html><body><main id="tasks"></main><script>document.getElementById("tasks").innerHTML="<article data-task=\\"js-1\\"><h2>Record group consent</h2></article>";</script></body></html>'
  elif path=='/guide.pdf': typ='application/pdf'; payload=PDF
  elif path=='/rate': status=429; extra={'Retry-After':'120'}; payload=b'Rate limited'
  elif path=='/forbidden': status=403; payload=b'No access'
  elif path=='/private': payload=b'SHOULD NOT HAVE BEEN FETCHED'
  else: status=404; payload=b'Not found'
  self.send_response(status); self.send_header('Content-Type',typ); self.send_header('Content-Length',str(len(payload)))
  for k,v in extra.items(): self.send_header(k,v)
  self.end_headers(); self.wfile.write(payload)

def run():
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler); thread=threading.Thread(target=server.serve_forever, daemon=True);thread.start()
 base=f'http://127.0.0.1:{server.server_port}'; sess=requests.Session(); receipts=[]; results={}
 def fetch(path, method):
  response=sess.get(base+path,timeout=5); receipts.append({'source':path,'method':method,'http_status':response.status_code,'sha256':hashlib.sha256(response.content).hexdigest(), 'bytes':len(response.content),'retry_after':response.headers.get('Retry-After')})
  return response
 try:
  structured={}; p='/api?page=1'; visited=set()
  while p and p not in visited:
   visited.add(p); r=fetch(p,'structured-api'); r.raise_for_status(); obj=r.json()
   structured.update({entry['id']:entry['title'] for entry in obj['items']});p=obj.get('next')
  results['api_only']=structured
  r=fetch('/feed.xml','rss'); r.raise_for_status()
  rssroot=ET.fromstring(r.content); results['feed_only']={item.findtext('guid'):item.findtext('title') for item in rssroot.findall('.//item')}
  r=fetch('/static.html','static-html'); r.raise_for_status()
  soup=BeautifulSoup(r.content,'html.parser'); results['static_html_only']={n.get('data-task'):n.get_text(' ',strip=True) for n in soup.select('main [data-task]')}
  raw_js=BeautifulSoup(fetch('/dynamic.html','static-js-probe').content,'html.parser')
  results['js_visible_to_static']={n.get('data-task'):n.get_text(' ',strip=True) for n in raw_js.select('main [data-task]')}
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_BIN',shutil.which('chromium') or '/usr/bin/chromium'),args=['--no-sandbox'])
   page=browser.new_page(); browser_hits={}; accessibility={}
   for path in ['/static.html','/dynamic.html']:
    page.set_content(fetch(path,'browser-fixture-delivery').text,wait_until='load')
    # Semantic DOM route and separate ARIA snapshot route, no screenshot/visual OCR claim.
    for item in page.locator('main [data-task]').all():
     browser_hits[item.get_attribute('data-task')]=item.inner_text().strip()
    accessibility[path]=page.locator('main').aria_snapshot()
   browser.close()
  results['headless_dom_only']=browser_hits
  results['aria_snapshot_text_only']={k:v for k,v in browser_hits.items() if any(v in x for x in accessibility.values())}
  pdf=fetch('/guide.pdf','pdf-text');pdf.raise_for_status()
  extracted=' '.join(page.extract_text() or '' for page in PdfReader(io.BytesIO(pdf.content)).pages)
  results['pdf_only']={'pdf-1':EXPECTED['pdf-1']} if EXPECTED['pdf-1'] in extracted else {}
  combined={}
  for method in ['api_only','feed_only','static_html_only','headless_dom_only','pdf_only']: combined.update(results[method])
  results['tiered']=combined
  rate=fetch('/rate','status-probe'); forbidden=fetch('/forbidden','status-probe'); missing=fetch('/missing','status-probe')
  rp=RobotFileParser();rp.parse(fetch('/robots.txt','robots').text.splitlines()); disallowed=not rp.can_fetch('NWB02-audit',base+'/private')
  failures=[{'source':'/rate','status':rate.status_code,'decision':'defer-no-immediate-retry','retry_after_seconds':rate.headers.get('Retry-After')}, {'source':'/forbidden','status':forbidden.status_code,'decision':'permission-blocked'}, {'source':'/missing','status':missing.status_code,'decision':'not-found-not-empty'}, {'source':'/private','status':'not-requested','decision':'robots-disallowed' if disallowed else 'robots-check-failed'}]
  summary={method:{'true_positive':sum(1 for k,v in found.items() if EXPECTED.get(k)==v), 'expected':len(EXPECTED), 'false_positive':sum(1 for k,v in found.items() if EXPECTED.get(k)!=v),'missed_ids':sorted(set(EXPECTED)-set(found))} for method,found in results.items()}
  assertions={'tiered_all_7':results['tiered']==EXPECTED,'static_misses_js':not results['js_visible_to_static'], 'aria_has_dynamic': 'js-1' in results['aria_snapshot_text_only'], 'rate_handled':rate.status_code==429 and rate.headers.get('Retry-After')=='120', 'forbidden_distinct':forbidden.status_code==403, 'missing_distinct':missing.status_code==404,'robots_respected':disallowed and not any(x['source']=='/private' for x in receipts)}
  return {'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'scope':'self-hosted synthetic fixtures only; not live sites, not authenticated school data', 'fixtures':EXPECTED, 'results_by_method':results,'scores':summary,'failures':failures,'assertions':assertions,'all_assertions_passed':all(assertions.values()),'source_receipts':receipts,'accessibility_snapshots':accessibility,'network_limitation':'external DNS/HTTP disabled in runner; only localhost test'}
 finally: server.shutdown();server.server_close()

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--out',default='NWB02_benchmark_results.json');args=parser.parse_args()
 result=run(); open(args.out,'w',encoding='utf-8').write(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({'all_assertions_passed':result['all_assertions_passed'],'scores':result['scores'],'failures':result['failures'],'assertions':result['assertions']}, indent=2))
 if not result['all_assertions_passed']: raise SystemExit(1)

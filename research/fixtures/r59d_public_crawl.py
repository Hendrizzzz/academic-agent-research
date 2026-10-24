"""R59D synthetic PUBLIC site experiment; stdlib only, no network / student data.
Run: python3 r59d_public_crawl.py (Python 3.10+)
This tests discovery/coverage, not PDF parsing, dynamic rendering or real sites.
"""
import json
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET

BASE = 'https://fixture.example'
ROBOTS = 'User-agent: *\nDisallow: /blocked/\nSitemap: https://fixture.example/sitemap.xml\n'
PAGES = {
 '/index.html': (200, 'text/html', '<a href="/assignments.html">Work</a><a href="/stream.html">Updates</a><a href="/detail.html">Detail</a><a href="/todo.html">To do</a><a href="https://elsewhere.example/private">External</a>'),
 '/sitemap.xml': (200, 'application/xml', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://fixture.example/assignments.html</loc></url><url><loc>https://fixture.example/detail.html</loc></url><url><loc>https://fixture.example/blocked/secret.html</loc></url></urlset>'),
 '/assignments.html': (200, 'text/html', '<article data-fact="formal">Assignment A due Nov 1</article><a href="/guide.txt">Public guide export</a>'),
 '/stream.html': (200, 'text/html', '<article data-fact="stream">Additional one-page essay</article>'),
 '/guide.txt': (200, 'text/plain', 'FACT|milestone|Project prototype checkpoint follows proposal approval'),
 '/detail.html': (200, 'text/html', '<div data-status="graded">Graded in detail</div>'),
 '/todo.html': (200, 'text/html', '<div data-status="not_turned_in">Not turned in preview</div>'),
 '/feed.xml': (200, 'application/atom+xml', '<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>urn:mock:feed1</id><title>Reading task</title><summary>Task from Atom only</summary></entry></feed>'),
 '/comments.json': (200, 'application/json', '{"items":[{"fact":"comment","body":"Deadline changed by comment"}]}'),
 '/blocked/secret.html': (200, 'text/html', '<article data-fact="forbidden">Do not read</article>'),
 '/private/task.html': (401, 'text/html', '<article data-fact="private">Login required</article>'),
 '/broken.html': (404, 'text/plain', 'Not found'),
}
EXPECTED = {'formal','stream','milestone','feed','comment','status_conflict'}

class Extractor(HTMLParser):
 def __init__(self):
  super().__init__(); self.links=[]; self.facts=set(); self.statuses=set()
 def handle_starttag(self, tag, attrs):
  a=dict(attrs)
  if tag == 'a' and 'href' in a: self.links.append(a['href'])
  if 'data-fact' in a: self.facts.add(a['data-fact'])
  if 'data-status' in a: self.statuses.add(a['data-status'])

def crawl(mode):
 robots=RobotFileParser(); robots.parse(ROBOTS.splitlines())
 frontier=['/index.html'] if mode!='sitemap' else []
 if mode=='sitemap':
  doc=ET.fromstring(PAGES['/sitemap.xml'][2]); frontier=[e.text.removeprefix(BASE) for e in doc.findall('.//{*}loc')]
 if mode=='hybrid': frontier+=['/feed.xml','/comments.json','/private/task.html','/broken.html']
 seen=set(); facts=set(); statuses=set(); rejected=[]; accessed=[]
 while frontier:
  path=frontier.pop(0)
  url=urljoin(BASE, path)
  if urlparse(url).netloc!='fixture.example': rejected.append(('external',path)); continue
  if path in seen: continue
  seen.add(path)
  if not robots.can_fetch('R59DTestBot',url): rejected.append(('robots',path)); continue
  status, typ, body=PAGES.get(path,(404,'text/plain',''))
  if status!=200: rejected.append((str(status),path)); continue
  accessed.append(path)
  if typ=='text/html':
   h=Extractor(); h.feed(body); facts|=h.facts; statuses|=h.statuses
   if mode!='sitemap': frontier += h.links
  elif typ=='text/plain':
   for f in re.findall(r'^FACT\|([a-z_]+)\|', body, re.M): facts.add(f)
  elif typ=='application/atom+xml':
   root=ET.fromstring(body)
   if root.find('.//{*}entry') is not None: facts.add('feed')
  elif typ=='application/json':
   facts|={x['fact'] for x in json.loads(body)['items']}
 if {'graded','not_turned_in'} <= statuses: facts.add('status_conflict')
 return {'mode':mode,'found':sorted(facts & EXPECTED),'recall':f'{len(facts & EXPECTED)}/{len(EXPECTED)}','accessed':accessed,'rejected':rejected}

if __name__=='__main__':
 results=[crawl(m) for m in ['sitemap','links','hybrid']]
 for r in results: print(json.dumps(r,sort_keys=True))
 assert [r['recall'] for r in results]==['1/6','4/6','6/6']
 assert all('/blocked/secret.html' not in r['accessed'] for r in results)
 assert all(not any('private' in path for path in r['accessed']) for r in results)
 assert all('elsewhere.example' not in path for r in results for path in r['accessed'])
 print('PASS: fixture-only discovery metrics and boundary assertions')

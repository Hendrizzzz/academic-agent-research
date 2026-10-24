#!/usr/bin/env python3
"""R63C fixture-only local UX, Python 3 standard library. No LMS access or submissions."""
import html, json, os, sqlite3, sys, tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

ROWS=[(f'f{i}',f'Task {i+1}','classwork','missing' if i<14 else 'assigned',f'fixture://classwork/{i}') for i in range(48)]+[
('s','Essay only in Stream','stream','candidate','fixture://stream/essay'),
('p','Future project milestone in PDF','pdf','candidate','fixture://pdf/milestone'),
('t','Exam 7','todo','missing','fixture://todo/exam'),
('d','Exam 7','detail','graded','fixture://detail/exam'),
('g','Leader-only group upload','team','assigned','fixture://group'),
('h','Personal handwritten reflection','human','assigned','fixture://reflection')]

def init(db):
 db.execute('CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY,title TEXT,channel TEXT,status TEXT,uri TEXT)')
 db.executemany('INSERT OR IGNORE INTO evidence VALUES(?,?,?,?,?)',ROWS);db.commit()

def triage(db):
 r=[dict(zip(['id','title','channel','status','uri'],v)) for v in db.execute('SELECT * FROM evidence')]
 out=[];exam=[x for x in r if x['title']=='Exam 7']
 if len(set(x['status'] for x in exam))>1:out.append(('CONFLICT','Exam 7',exam))
 for x in r:
  if x in exam:continue
  typ={'stream':'CANDIDATE','pdf':'CANDIDATE','team':'GROUP OWNER','human':'HUMAN ONLY'}.get(x['channel'],x['status'].upper())
  out.append((typ,x['title'],[x]))
 return out

def render(db,overlay=False):
 cards=triage(db);focus={'CONFLICT','CANDIDATE','GROUP OWNER','HUMAN ONLY'}
 if overlay:cards=[c for c in cards if c[0] in focus]
 body=''.join('<details><summary><b>'+html.escape(typ)+'</b> '+html.escape(title)+'</summary><ul>'+''.join('<li>'+html.escape(e['channel']+' | '+e['status']+' | '+e['uri'])+'</li>' for e in ev)+'</ul></details>' for typ,title,ev in cards)
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Evidence inbox</title><style>body{{font:16px system-ui;background:#f4f6fa;color:#142033}}main{{max-width:{'400px' if overlay else '880px'};margin:20px auto;padding:24px;background:white;border:1px solid #ccd5e1;border-radius:12px}}details{{padding:12px;border:1px solid #ccd5e1;border-radius:7px;margin:8px 0}}summary{{cursor:pointer}}summary:focus-visible,a:focus-visible{{outline:3px solid blue}}b{{font-size:12px;background:#eef0f6;padding:4px}}li{{overflow-wrap:anywhere}}</style></head><body><main><h1>{'Context sidebar' if overlay else 'Evidence inbox'}</h1><p>Fictional fixture only: 48 formal cards, 14 missing flags, 2 non-card tasks, 1 status conflict, 1 team gate, 1 human gate.</p><nav><a href="/?view=inbox">Inbox</a> | <a href="/?view=overlay">Sidebar</a></nav>{body}<p>Read-only prototype; not a verified LMS connection or user test.</p></main></body></html>'''

def check():
 with tempfile.TemporaryDirectory() as d:
  p=os.path.join(d,'local.sqlite');db=sqlite3.connect(p);init(db)
  assert len(triage(db))==53
  assert sum(x[0]=='CANDIDATE' for x in triage(db))==2
  assert sum(x[0]=='CONFLICT' for x in triage(db))==1
  assert sum(x[0]=='MISSING' for x in triage(db))==14
  assert 'Task 1' not in render(db,True) and 'Essay only in Stream' in render(db,True)
  db.close();db=sqlite3.connect(p)
  assert db.execute('SELECT count(*) FROM evidence').fetchone()[0]==54
  db.close();print(json.dumps({'result':'PASS','rows':54,'cards':53,'formal':48,'formal_missing':14,'persisted':True,'two_views':True}))

def serve():
 p=os.path.abspath('R63C_fixture.sqlite');db=sqlite3.connect(p);init(db);db.close()
 class H(BaseHTTPRequestHandler):
  def do_GET(self):
   view=parse_qs(urlsplit(self.path).query).get('view',['inbox'])[0]
   with sqlite3.connect(p) as conn:data=render(conn,view=='overlay').encode()
   self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 print('Synthetic UI only: http://127.0.0.1:8763')
 HTTPServer(('127.0.0.1',8763),H).serve_forever()

if __name__=='__main__':check() if '--test' in sys.argv else serve()

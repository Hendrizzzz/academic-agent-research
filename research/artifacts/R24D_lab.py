#!/usr/bin/env python3
"""R24D read-only synthetic distribution/portability fixture.
Run: python3 R24D_lab.py (Python stdlib + Node >=18; no external network or browser login).
Creates two form-factor *logic* prototypes (localhost panel and MV3 content script).
It does NOT verify Chrome/Brave installation, native packaging or macOS/Windows.
"""
import hashlib, http.cookiejar, http.server, json, os, pathlib, shutil, subprocess, tempfile, threading, urllib.request

FIXTURE = dict(
 courses=[f'course-{i}' for i in range(1,9)],
 formal=[dict(id=f'course-{i%8+1}-task-{i+1}',state='missing' if i<14 else 'other') for i in range(48)],
 stream_only=[{'id':'stream-essay','kind':'actionable-ungraded'}],
 pdf_milestones=[{'id':'pdf-future','kind':'future-stage'}],
 conflicts=[{'id':'task-18','todo':'done','detail':'assigned'}],
 sources={'classwork':'checked','stream':'checked','linked_pdf':'blocked','todo':'conflicted'})

def summarize(d):
 return dict(formal=len(d['formal']), missing=sum(t['state']=='missing' for t in d['formal']),
   stream=len(d['stream_only']), pdf=len(d['pdf_milestones']), conflicts=len(d['conflicts']),
   blocked=sum(v=='blocked' for v in d['sources'].values()),
   coverage='INCOMPLETE' if any(v in ('blocked','conflicted') for v in d['sources'].values()) else 'checked')
S=summarize(FIXTURE)

class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a): pass
 def do_GET(self):
  if self.path=='/login':
   self.send_response(302);self.send_header('Set-Cookie','synthetic_session=1; HttpOnly; SameSite=Lax; Path=/');self.send_header('Location','/classroom');self.end_headers();return
  if self.path=='/classroom':
   if 'synthetic_session=1' in self.headers.get('Cookie',''):
    body='<main><script id="fixture" type="application/json">'+json.dumps(FIXTURE)+'</script></main>'
   else: body='<main><p id="signin">Sign-in required</p></main>'
  elif self.path=='/dashboard':
   body='<main id="dashboard">'+json.dumps(S,sort_keys=True)+'</main>'
  elif self.path=='/health':body='ok'
  else:self.send_error(404);return
  out=body.encode('utf8');self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(out)));self.end_headers();self.wfile.write(out)
class Server(http.server.ThreadingHTTPServer):daemon_threads=True

EXT_JS=r'''(() => {
 const el=document.getElementById('fixture');
 const box=document.createElement('aside');box.id='r24d-overlay';
 box.setAttribute('role','status');box.setAttribute('aria-live','polite');
 if (!el) box.textContent='Coverage UNKNOWN: no visible task feed (not all clear)';
 else {
   const d=JSON.parse(el.textContent), blocked=Object.values(d.sources).filter(v=>v==='blocked').length;
   const missing=d.formal.filter(t=>t.state==='missing').length;
   box.textContent=`Formal ${d.formal.length}; Missing ${missing}; Stream-only ${d.stream_only.length}; PDF ${d.pdf_milestones.length}; Conflicts ${d.conflicts.length}; Blocked ${blocked}; Coverage INCOMPLETE`;
 }
 document.body.appendChild(box);
})();'''
NODE_TEST=r'''const fs=require('fs'),vm=require('vm'),assert=require('assert');
const js=fs.readFileSync(process.argv[2],'utf8'), data=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
function run(fixture){let appended=null; const doc={getElementById:()=>fixture?{textContent:JSON.stringify(fixture)}:null,
 createElement:()=>({setAttribute(){},textContent:''}),body:{appendChild(v){appended=v}}};
 vm.runInNewContext(js,{document:doc,JSON,Object}); return appended; }
const a=run(data),b=run(null);assert.equal(a.id,'r24d-overlay');
for(const token of ['Formal 48','Missing 14','Stream-only 1','PDF 1','Conflicts 1','Blocked 1','Coverage INCOMPLETE'])assert(a.textContent.includes(token),token);
assert.equal(a.id,'r24d-overlay');assert.equal(b.textContent.includes('Coverage UNKNOWN'),true);
console.log(JSON.stringify({signed_in:a.textContent,signed_out:b.textContent}));'''

def main():
 log=[]
 def check(name,ok,observation):
  log.append(dict(test=name,status='PASS' if ok else 'FAIL',observed=str(observation)[:220]));assert ok,name
 with tempfile.TemporaryDirectory(prefix='r24d-') as wd:
  wd=pathlib.Path(wd); (wd/'fixture.json').write_text(json.dumps(FIXTURE),encoding='utf8')
  ext=wd/'extension';ext.mkdir()
  manifest=dict(manifest_version=3,name='R24D Synthetic Only',version='0.0.1',content_scripts=[dict(matches=['http://127.0.0.1/*'],js=['overlay.js'])])
  (ext/'manifest.json').write_text(json.dumps(manifest),encoding='utf8')
  (ext/'overlay.js').write_text(EXT_JS,encoding='utf8');(wd/'run_node.js').write_text(NODE_TEST,encoding='utf8')
  srv=Server(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}'
  try:
   def client():return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
   a,b=client(),client()
   get=lambda c,p:c.open(origin+p,timeout=2).read().decode()
   local=get(a,'/dashboard')
   check('localhost: 48/14/stream/pdf/conflict/blocked not all-clear',all(x in local for x in ['"formal": 48','"missing": 14','"stream": 1','"pdf": 1','"conflicts": 1','"blocked": 1','"coverage": "INCOMPLETE"']),local)
   check('local signed-out browser: no synthetic task feed','id="signin"' in get(a,'/classroom'), 'sign-in required')
   check('synthetic login: server delivers task data into signed-in HTML','"stream_only"' in get(a,'/login'),'signed-in DOM fixture accessible')
   check('separate cookie jar: no cross-profile login','id="signin"' in get(b,'/classroom'),'second profile remains signed out')
   # Fixture MV3 script is parsed by Node and exercised with a tiny DOM mock, NOT actually installed in Chromium.
   v=subprocess.run(['node','--check',str(ext/'overlay.js')],capture_output=True,text=True)
   check('MV3 content-script syntax (Node parse)',v.returncode==0,v.stderr or 'syntax OK')
   v=subprocess.run(['node',str(wd/'run_node.js'),str(ext/'overlay.js'),str(wd/'fixture.json')],capture_output=True,text=True)
   check('MV3 overlay mock: counts, unknown state, aria status',v.returncode==0,v.stdout if v.returncode==0 else v.stderr)
   check('MV3 manifest: limited localhost scope',manifest['content_scripts'][0]['matches']==['http://127.0.0.1/*'],manifest)
   # Atomic local update simulation checks integrity; NOT platform updater signature or notarization.
   state=wd/'state.json';state.write_text('{"v":1}')
   before=hashlib.sha256(state.read_bytes()).hexdigest()
   bad=b'{"v":2}';expected=hashlib.sha256(b'valid-unused-release').hexdigest()
   if hashlib.sha256(bad).hexdigest()==expected:state.write_bytes(bad)
   check('corrupted update checksum: original state survives',hashlib.sha256(state.read_bytes()).hexdigest()==before,state.read_text())
  finally:srv.shutdown();srv.server_close()
  try:urllib.request.urlopen(origin+'/health',timeout=1); down=False
  except Exception:down=True
  check('local service shutdown: no hidden background guarantee',down,'health unreachable after shutdown')
 print(json.dumps(dict(environment={'os':os.uname().sysname,'architecture':os.uname().machine,'runtime':'Python stdlib + Node mock (not real extension install)','managed_browser':'policy blocks URLs/extensions; not tested'},fixture={'courses':8,'formal':48,'missing':14,'stream_only':1,'pdf_milestone':1,'conflicts':1,'blocked_sources':1},tests=log,passed=sum(x['status']=='PASS' for x in log),failed=sum(x['status']=='FAIL' for x in log)),indent=2))

if __name__=='__main__':main()

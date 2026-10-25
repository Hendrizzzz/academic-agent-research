#!/usr/bin/env python3
"""R64D deterministic synthetic fault-injection probe. No accounts, AI calls or network."""
import argparse, hashlib, json, os, sqlite3, subprocess, sys, tempfile
from pathlib import Path

ROUTES = ('classwork', 'stream', 'comments', 'materials')
def fixture():
    events=[]
    for i in range(48):
        course = i % 8
        events.append(dict(id=f'formal-{i:02}', task=f'T{i:02}', course=f'C{course}', route='classwork', status='missing' if i < 14 else 'assigned', requirement=f'Synthetic instruction {i}'))
    events.append(dict(id='stream-only', task='S1', course='C2', route='stream', status='unverified', requirement='One-page essay: externally submitted, cannot verify in LMS'))
    events.append(dict(id='pdf-milestone', task='P1', course='C4', route='materials', status='planned', requirement='Deliver phase-one proposal before final package'))
    events.append(dict(id='comment-amendment', task='T20', course='C4', route='comments', status='note', requirement='Revised requirement: attach peer review'))
    return events

def connect(db):
    c=sqlite3.connect(db)
    c.execute('PRAGMA journal_mode=WAL')
    c.executescript('''CREATE TABLE IF NOT EXISTS inbox (id TEXT, digest TEXT, data TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(id,digest));
    CREATE TABLE IF NOT EXISTS tasks (task TEXT PRIMARY KEY, course TEXT, status TEXT, route TEXT, requirement TEXT);
    CREATE TABLE IF NOT EXISTS evidence (task TEXT, route TEXT, value TEXT, PRIMARY KEY(task,route));
    CREATE TABLE IF NOT EXISTS coverage (course TEXT, route TEXT, state TEXT, PRIMARY KEY(course,route));
    CREATE TABLE IF NOT EXISTS notices (id TEXT PRIMARY KEY, message TEXT);''')
    return c

def spool(c,events):
    for e in events:
        raw=json.dumps(e,sort_keys=True,separators=(',',':'))
        digest=hashlib.sha256(raw.encode()).hexdigest()[:16]
        c.execute('INSERT OR IGNORE INTO inbox(id,digest,data) VALUES(?,?,?)',(e['id'],digest,raw))
    for course in range(8):
        for route in ROUTES:
            c.execute('INSERT OR IGNORE INTO coverage VALUES(?,?,?)',(f'C{course}',route,'denied' if (course,route)==(5,'materials') else 'ok'))
    c.commit()

def worker(db,crash_at=0):
    c=connect(db)
    rows=c.execute('SELECT id,digest,data FROM inbox WHERE done=0 ORDER BY id,digest').fetchall()
    for number,(id,digest,raw) in enumerate(rows,1):
        e=json.loads(raw)
        with c: # all local state changes & queue acknowledgement share one transaction
            if e['route']=='comments':
                c.execute('INSERT OR REPLACE INTO evidence VALUES(?,?,?)',(e['task'],'comments',e['requirement']))
            else:
                c.execute('INSERT OR REPLACE INTO tasks VALUES(?,?,?,?,?)',(e['task'],e['course'],e['status'],e['route'],e['requirement']))
                c.execute('INSERT OR REPLACE INTO evidence VALUES(?,?,?)',(e['task'],e['route'],e['requirement']))
            if id=='formal-00':
                c.execute('INSERT OR REPLACE INTO evidence VALUES(?,?,?)',('T00','detail','turned_in'))
            c.execute('INSERT OR IGNORE INTO notices VALUES(?,?)',(digest,'Observed '+id))
            if number==crash_at: os._exit(73)  # deliberate hard exit before this transaction commits
            c.execute('UPDATE inbox SET done=1 WHERE id=? AND digest=?',(id,digest))
    c.close()

def metrics(c):
    q=lambda sql:c.execute(sql).fetchone()[0]
    return dict(tasks=q('SELECT COUNT(*) FROM tasks'),missing=q("SELECT COUNT(*) FROM tasks WHERE status='missing'"),stream=q("SELECT COUNT(*) FROM tasks WHERE route='stream'"),milestones=q("SELECT COUNT(*) FROM tasks WHERE route='materials'"),covered=q("SELECT COUNT(*) FROM coverage WHERE state='ok'"),denied=q("SELECT COUNT(*) FROM coverage WHERE state='denied'"),pending=q('SELECT COUNT(*) FROM inbox WHERE done=0'),processed=q('SELECT COUNT(*) FROM inbox WHERE done=1'),notifications=q('SELECT COUNT(*) FROM notices'),conflicts=q("SELECT COUNT(*) FROM tasks t JOIN evidence e ON t.task=e.task WHERE t.status='missing' AND e.route='detail' AND e.value='turned_in'"),updated_comments=q("SELECT COUNT(*) FROM evidence WHERE route='comments'"))

def render(c,root):
    m=metrics(c)
    pending=c.execute("SELECT task,course,status,route FROM tasks WHERE status IN ('missing','unverified','planned') ORDER BY course,task").fetchall()
    digest='SYNTHETIC daily digest / NOT A LIVE LMS SCAN\n'+ '\n'.join(f'{t} [{course}] {status} ({route})' for t,course,status,route in pending)+'\nCoverage: 31/32 routes OK, 1 denied; do NOT claim all clear.\n'
    (root/'R64D_digest.txt').write_text(digest)
    import html
    trs='\n'.join(f'<tr><td>{html.escape(t)}</td><td>{html.escape(course)}</td><td>{html.escape(status)}</td><td>{html.escape(route)}</td></tr>' for t,course,status,route in pending)
    view=f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>R64D synthetic local inbox</title><style>body{{font:16px system-ui;max-width:850px;margin:2rem auto;line-height:1.5;padding:0 1rem}} table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #888;padding:.6rem;text-align:left}}.warn{{border-left:5px solid #a60;padding:1rem;background:#fff8e8}}</style><main><h1>Academic evidence inbox (synthetic)</h1><p class="warn" role="status">Incomplete source coverage: {m['denied']} attachment route denied. {m['conflicts']} conflicting submission state. Verify before claiming done.</p><p>{m['tasks']} obligations; {m['missing']} displayed missing. This is NOT a live account.</p><table><caption>Source-linked exception queue</caption><thead><tr><th>Task</th><th>Course</th><th>Status</th><th>Source</th></tr></thead><tbody>{trs}</tbody></table></main></html>'''
    (root/'R64D_inbox.html').write_text(view)

def main():
    a=argparse.ArgumentParser();a.add_argument('--worker');a.add_argument('--crash-at',type=int,default=0);a.add_argument('--output',default='.')
    args=a.parse_args()
    if args.worker:
        worker(args.worker,args.crash_at);return
    root=Path(args.output);root.mkdir(parents=True,exist_ok=True)
    db=str(root/'R64D_probe.sqlite')
    if Path(db).exists(): Path(db).unlink()
    c=connect(db);spool(c,fixture())
    first=subprocess.run([sys.executable,__file__,'--worker',db,'--crash-at','22'],capture_output=True)
    before=metrics(c)
    assert first.returncode==73 and before['processed']==21 and before['pending']==30,(first.returncode,before)
    second=subprocess.run([sys.executable,__file__,'--worker',db],capture_output=True)
    after=metrics(c)
    assert second.returncode==0 and all([after['tasks']==50,after['missing']==14,after['stream']==1,after['milestones']==1,after['covered']==31,after['denied']==1,after['conflicts']==1,after['pending']==0,after['notifications']==51])
    spool(c,fixture());worker(db);replay=metrics(c)
    assert replay==after,(after,replay)
    revised=fixture()[-1].copy();revised['requirement']='Revised again: attach peer review AND attribution log'
    spool(c,[revised]);worker(db);revision=metrics(c)
    assert revision['notifications']==52 and revision['updated_comments']==1 and c.execute("SELECT value FROM evidence WHERE task='T20' AND route='comments'").fetchone()[0]==revised['requirement']
    # A read-only baseline with no persisted event inbox has no stored completion after process death;
    # we do not claim it cannot re-fetch or that the durable version handles remote side effects.
    render(c,root)
    log=dict(date='2026-10-25',environment=dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,network=False,scope='synthetic local SQLite only'),events_first_scan=len(fixture()),hard_exit_code=first.returncode,after_hard_exit=before,after_resume=after,after_exact_replay=replay,after_comment_revision=revision,assertions='PASS',limitations=['No real LMS, browser, OAuth, model, UI user study, or distributed engine run','No crash after remote side effect; exactly-once school submission NOT shown','Derived task counts are synthetic structure, not replay of private student content'])
    (root/'R64D_run.json').write_text(json.dumps(log,indent=2)+'\n')
    print(json.dumps(log,indent=2))
if __name__=='__main__':main()

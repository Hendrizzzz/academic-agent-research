#!/usr/bin/env python3
"""R64E isolated synthetic study: deterministic architecture and two inspectable UI renderers.
No network, accounts, school data, libraries, or write actions; Python 3.9+ stdlib only.
Run: python3 R64E_complexity_probe.py [output-directory]
"""
from __future__ import annotations
import hashlib, html, json, sqlite3, sys, tempfile
from pathlib import Path

COVERAGE = ('ok', 'blocked', 'stale', 'unvisited')

def fixture():
    # Shape only resembles eight current courses, 48 cards, 14 missing; everything else is fabricated.
    counts = [20, 3, 2, 9, 5, 9, 0, 0]
    events = []
    k=0
    for course,n in enumerate(counts):
        for _ in range(n):
            k += 1
            events.append(dict(task=f'T{k:02d}', course=f'Course {course+1}', channel='classwork',
                               text='formal assigned card', status='missing' if k<=14 else 'assigned'))
    events += [dict(task='STREAM', course='Course 6', channel='stream',text='submit one-page essay',status='assigned'),
               dict(task='PROJECT',course='Course 4',channel='pdf',text='stage 2 milestone',status='assigned'),
               dict(task='CONFLICT',course='Course 4',channel='todo',text='not turned in',status='missing'),
               dict(task='CONFLICT',course='Course 4',channel='detail',text='graded',status='graded'),
               dict(task='GROUP',course='Course 6',channel='peer',text='peer says uploaded',status='uploaded_by_peer'),
               dict(task='GROUP',course='Course 6',channel='detail',text='my own LMS acknowledged',status='turned_in')]
    return events

def connect(path):
    db=sqlite3.connect(str(path)); db.execute('PRAGMA journal_mode=WAL')
    db.executescript('''CREATE TABLE IF NOT EXISTS observations(
       fingerprint TEXT PRIMARY KEY, task TEXT, course TEXT, channel TEXT, status TEXT, body TEXT);
       CREATE TABLE IF NOT EXISTS scans(course TEXT, channel TEXT, state TEXT,
           PRIMARY KEY(course, channel));''')
    return db

def ingest(db, observations):
    added=0
    for e in observations:
        data = json.dumps(e,sort_keys=True)
        hash_ = hashlib.sha256(data.encode()).hexdigest()
        added+= db.execute('INSERT OR IGNORE INTO observations VALUES (?,?,?,?,?,?)',
            (hash_,e['task'],e['course'],e['channel'],e['status'],e['text'])).rowcount
    db.commit(); return added

def scan(db, course, channel, state):
    assert state in COVERAGE
    db.execute('INSERT INTO scans VALUES (?,?,?) ON CONFLICT(course,channel) DO UPDATE SET state=excluded.state',
               (course,channel,state)); db.commit()

def reconcile(db):
    data={}
    for task,course,channel,status,text in db.execute('SELECT task,course,channel,status,body FROM observations ORDER BY rowid'):
        item=data.setdefault(task,dict(task=task,course=course,claims=[],state='unknown'))
        item['claims'].append(dict(channel=channel,status=status,text=text))
    for item in data.values():
        statuses={c['status'] for c in item['claims']}
        # Conflicting remote status never silently becomes a definitive completion.
        if 'graded' in statuses and 'missing' in statuses: item['state']='disputed'
        elif 'turned_in' in statuses: item['state']='confirmed_by_detail'
        elif 'missing' in statuses: item['state']='needs_review'
        elif 'uploaded_by_peer' in statuses: item['state']='unverified_team_handoff'
        else: item['state']='planned'
    problems=[f'{course}/{channel}:{state}' for course,channel,state in
        db.execute("SELECT course,channel,state FROM scans WHERE state!='ok'")]
    # A completed audit is conditional on enumerated, successful scans; unreadable is not empty.
    return list(data.values()), problems

def naive(events):
    # Deliberate baseline: only formal classwork cards, last status per task, assumes scanned is complete.
    data={e['task']:e['status'] for e in events if e['channel']=='classwork'}
    return len(data), len([s for s in data.values() if s=='missing'])

def render(items, problems, mode):
    # Two inspectable offline views; no JS, network calls, or speculative status colors.
    exceptions=[x for x in items if x['state'] in ('disputed','needs_review','unverified_team_handoff')]
    outside=[x for x in items if x['task'] in ('STREAM','PROJECT')]
    def row(x):
        channels=', '.join(html.escape(c['channel']+':'+c['status']) for c in x['claims'])
        return (f'<li class="task"><strong>{html.escape(x["task"])} '
                f'<span>· {html.escape(x["state"])}</span></strong>'
                f'<small>{channels}</small></li>')
    title='Today, only the exceptions.' if mode=='slip' else 'Every claim, kept separate.'
    subtitle=('A small decision slip. It is not an all-clear.' if mode=='slip' else
              'Audit view with provenance; unverified claims remain visible.')
    body='<section><h2>Needs attention</h2><ul>'+''.join(map(row,exceptions))+'</ul></section>'
    body+='<section><h2>Outside formal cards</h2><ul>'+''.join(map(row,outside))+'</ul></section>'
    body+='<section><h2>Unknown coverage</h2><ul>'+''.join(f'<li>{html.escape(x)}</li>' for x in problems)+'</ul></section>'
    if mode=='cockpit':
        body+='<details open><summary>All task keys with source claims</summary><ol>'+''.join(map(row,items))+'</ol></details>'
    css="""*{box-sizing:border-box}body{margin:0;background:#f2f4f6;color:#17202a;font:16px/1.5 system-ui,-apple-system,sans-serif}
main{max-width:960px;margin:36px auto;padding:0 18px}header{border-radius:22px;padding:32px;background:#14273a;color:#fff}
.eyebrow{letter-spacing:.14em;text-transform:uppercase;font-size:12px;font-weight:750;color:#b9dfd4}
h1{font-size:clamp(1.7rem,4vw,3rem);line-height:1.15;margin:12px 0}h2{font-size:1.2rem;margin:0 0 16px}
.status{color:#fff;padding:12px 15px;background:#314d60;border-radius:10px;display:inline-block}header p{max-width:52ch}
section,details{margin:18px 0;padding:22px;border:1px solid #d7dfe7;background:#fff;border-radius:16px}
section ul,details ol{padding-left:23px;margin:0}.task{margin-bottom:12px}.task small{display:block;color:#536377;margin-top:3px}
li{overflow-wrap:anywhere}li strong span{font-weight:450}details summary{cursor:pointer;font-weight:700;margin-bottom:12px}
:focus-visible{outline:3px solid #005ab5;outline-offset:4px}@media(max-width:550px){main{margin:10px auto}header{padding:20px}section{padding:17px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}"""
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>R64E {mode}</title><style>{css}</style></head><body><main>'
            f'<header><div class="eyebrow">R64E · synthetic demo</div><h1>{title}</h1><p>{subtitle}</p>'
            f'<p class="status" role="status">{len(items)} task keys · {len(exceptions)} review states '
            f'· {len(problems)} coverage gaps</p></header>{body}</main></body></html>')

def run(where):
    where.mkdir(parents=True,exist_ok=True)
    events=fixture()
    # Use a fresh private synthetic database for each run, never overwrite a user's database.
    tmpdb=Path(tempfile.mkdtemp(prefix='r64e-fixture-'))/'probe.sqlite3'
    db=connect(tmpdb)
    first=ingest(db,events)
    second=ingest(db,events)
    for course in range(1,9):
        for channel in ['classwork','stream','comments','pdf']:
            scan(db,f'Course {course}',channel,'ok')
    scan(db,'Course 4','pdf','blocked')
    scan(db,'Course 5','comments','stale')
    db.close()
    db=connect(tmpdb)  # explicit process-equivalent reopen / checkpoint survival
    items,problems=reconcile(db)
    index={x['task']:x for x in items}
    assert len([e for e in events if e['channel']=='classwork'])==48
    assert len([e for e in events if e['channel']=='classwork' and e['status']=='missing'])==14
    assert first==len(events) and second==0,(first,second)
    assert len(items)==52,(len(items)) # 48 + stream+project+conflict+group
    assert len(problems)==2
    assert index['CONFLICT']['state']=='disputed'
    assert index['GROUP']['state']=='confirmed_by_detail'
    assert len(index['GROUP']['claims'])==2
    assert index['STREAM']['claims'][0]['channel']=='stream'
    assert index['PROJECT']['claims'][0]['channel']=='pdf'
    assert naive(events)==(48,14)
    # Falsifier: peer claim without the student's remote receipt must remain uncertain.
    transient=connect(':memory:')
    assert ingest(transient,[dict(task='ONLY_PEER',course='Course X',channel='peer',
                        text='other member uploaded',status='uploaded_by_peer')])==1
    peer_items,_=reconcile(transient)
    assert peer_items[0]['state']=='unverified_team_handoff'
    transient.close()
    for mode in ('slip','cockpit'):
        target=where/(f'{mode}.html'); target.write_text(render(items,problems,mode),encoding='utf8')
        assert target.stat().st_size>1000
    report=dict(label='synthetic fixture, not real student measurement',passes=15, formal_cards=48,
                formal_missing=14, distinct_tasks=len(items), naive_keys=48, extra_non_card_keys=4,
                idempotent_first=first,idempotent_repoll=second,disputed=index['CONFLICT']['state'],
                peer_only_never_confirmed=peer_items[0]['state']=='unverified_team_handoff',
                coverage_gaps=problems, output_modes=['slip.html','cockpit.html'])
    (where/'probe_results.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    db.close(); print(json.dumps(report,indent=2))

if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(tempfile.mkdtemp(prefix='R64E-')))

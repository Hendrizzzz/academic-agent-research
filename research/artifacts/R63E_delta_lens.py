#!/usr/bin/env python3
"""R63E Delta Lens: local, synthetic-only contrast between an LMS checklist and source-aware flight recorder.
Run: python R63E_delta_lens.py --output R63E_delta_lens.html
     python R63E_delta_lens.py --test
No LMS logins, scraping, network calls, automation, or model inference.
"""
import argparse
import hashlib
import html
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

CHANNELS = ('formal', 'stream', 'pdf', 'comments', 'submission')
COURSES = tuple(f'Course {i}' for i in range(1, 9))

def synthetic_fixture():
    """De-identified, illustrative, not a recreation of actual coursework."""
    items = []
    for i in range(48):
        items.append({'id':f'f{i+1:02}', 'course': COURSES[i%8],
                      'title':f'Formal work {i+1:02}', 'channel':'formal',
                      'status': 'missing' if i<14 else 'assigned' if i<19 else 'done',
                      'fingerprint':f'formal revision 1 {i}', 'evidence':'formal card'})
    items.append({'id':'s-essay','course':'Course 7','title':'One-page essay (Stream prose)',
                  'channel':'stream','status':'assigned','fingerprint':'essay due Oct 30',
                  'evidence':'Stream announcement only'})
    items.extend([
        {'id':'p-m1','course':'Course 5','title':'Future project milestone A',
         'channel':'pdf','status':'upcoming','fingerprint':'PDF revision 1 milestone A', 'evidence':'PDF p.2'},
        {'id':'p-m2','course':'Course 5','title':'Future project milestone B',
         'channel':'pdf','status':'upcoming','fingerprint':'PDF revision 1 milestone B', 'evidence':'PDF p.3'},
    ])
    return items

class Ledger:
    def __init__(self, filename):
        self.db=sqlite3.connect(filename)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS observation (
           account TEXT NOT NULL, id TEXT NOT NULL, course TEXT NOT NULL, channel TEXT NOT NULL,
           title TEXT NOT NULL, status TEXT NOT NULL, hash TEXT NOT NULL, evidence TEXT NOT NULL,
           PRIMARY KEY(account, id, channel));
          CREATE TABLE IF NOT EXISTS history (
           event INTEGER PRIMARY KEY AUTOINCREMENT, account TEXT NOT NULL, id TEXT NOT NULL,
           channel TEXT NOT NULL, change TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS coverage (
           account TEXT NOT NULL, course TEXT NOT NULL, channel TEXT NOT NULL,
           state TEXT NOT NULL CHECK (state IN ('checked','blocked','stale','unscanned')),
           PRIMARY KEY(account,course,channel));
          CREATE TABLE IF NOT EXISTS claim (
           account TEXT NOT NULL, id TEXT NOT NULL, provider TEXT NOT NULL, status TEXT NOT NULL,
           PRIMARY KEY(account,id,provider));
          CREATE TABLE IF NOT EXISTS receipt (
           account TEXT NOT NULL, id TEXT NOT NULL, phase TEXT NOT NULL,
           PRIMARY KEY(account,id));
        ''')
    def observe(self, account, item):
        digest = hashlib.sha256(item['fingerprint'].encode()).hexdigest()
        row=self.db.execute('SELECT hash FROM observation WHERE account=? AND id=? AND channel=?',
                            (account,item['id'],item['channel'])).fetchone()
        if row and row[0]==digest: return False
        change='NEW' if not row else 'CHANGED'
        with self.db:
            self.db.execute('INSERT INTO observation VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(account,id,channel) DO UPDATE SET title=excluded.title,status=excluded.status,hash=excluded.hash,evidence=excluded.evidence',
                           (account,item['id'],item['course'],item['channel'],item['title'],item['status'],digest,item['evidence']))
            self.db.execute('INSERT INTO history(account,id,channel,change) VALUES(?,?,?,?)',
                           (account,item['id'],item['channel'],change))
        return True
    def cover(self, account, course, channel, state):
        assert channel in CHANNELS and state in ('checked','blocked','stale','unscanned')
        with self.db:
            self.db.execute('INSERT INTO coverage VALUES(?,?,?,?) ON CONFLICT(account,course,channel) DO UPDATE SET state=excluded.state',
                            (account,course,channel,state))
    def set_claim(self,account,item_id,provider,status):
        with self.db:
            self.db.execute('INSERT INTO claim VALUES(?,?,?,?) ON CONFLICT(account,id,provider) DO UPDATE SET status=excluded.status',
                            (account,item_id,provider,status))
    def receipt(self,account,item_id,phase):
        assert phase in ('prepared','uploaded_unverified','confirmed','unknown')
        with self.db:
            self.db.execute('INSERT INTO receipt VALUES(?,?,?) ON CONFLICT(account,id) DO UPDATE SET phase=excluded.phase',
                            (account,item_id,phase))
    def findings(self,account):
        unresolved=self.db.execute('SELECT course,channel,state FROM coverage WHERE account=? AND state!=? ORDER BY course,channel',
                                   (account,'checked')).fetchall()
        total=self.db.execute('SELECT COUNT(*) FROM coverage WHERE account=?',(account,)).fetchone()[0]
        conflicts=self.db.execute('SELECT id FROM claim WHERE account=? GROUP BY id HAVING COUNT(DISTINCT status)>1',(account,)).fetchall()
        receipts=self.db.execute('SELECT id,phase FROM receipt WHERE account=? AND phase!=?', (account,'confirmed')).fetchall()
        events=self.db.execute('SELECT id,channel,change FROM history WHERE account=? ORDER BY event DESC',(account,)).fetchall()
        work=self.db.execute('SELECT id,course,title,channel,status,evidence FROM observation WHERE account=? ORDER BY id',(account,)).fetchall()
        # Completeness is defined over the explicit planned surface, never inferred from absence of rows.
        full=total==len(COURSES)*len(CHANNELS) and not unresolved
        return dict(full=full, unresolved=unresolved, conflicts=conflicts, receipts=receipts, events=events, work=work)
    def close(self): self.db.close()

def demo(path):
    l=Ledger(path)
    account='anonymous-fixture-A'
    for c in COURSES:
        for ch in CHANNELS: l.cover(account,c,ch,'checked')
    for i in synthetic_fixture(): l.observe(account,i)
    # Mimic the real *type* of ambiguity; these are not actual private student facts.
    l.cover(account,'Course 2','comments','blocked')
    l.cover(account,'Course 5','pdf','stale')
    l.set_claim(account,'f09','list','missing')
    l.set_claim(account,'f09','detail','turned_in')
    l.receipt(account,'f21','uploaded_unverified')
    old=next(x for x in synthetic_fixture() if x['id']=='p-m2')
    new={**old,'fingerprint':'PDF revision 2 milestone B: new prerequisite','evidence':'PDF p.3 (changed)'}
    l.observe(account,new)
    findings=l.findings(account)
    l.close()
    return findings

def render(findings, output):
    esc=lambda v: html.escape(str(v),quote=True)
    def rows(work):
        return ''.join(f'<tr><td>{esc(c)}</td><td>{esc(t)}</td><td>{esc(ch)}</td><td>{esc(s)}</td></tr>' for _,c,t,ch,s,_ in work)
    events=''.join(f'<li><span class="flag">{esc(change)}</span><b>{esc(item)}</b><small>via {esc(channel)}</small></li>' for item,channel,change in findings['events'][:7])
    gaps=''.join(f'<li>{esc(c)} · {esc(ch)} <strong>{esc(st)}</strong></li>' for c,ch,st in findings['unresolved'])
    conflicts=''.join(f'<li>{esc(r[0])}: incompatible reported states; open source</li>' for r in findings['conflicts'])
    receipts=''.join(f'<li>{esc(id)}: {esc(phase)} is NOT confirmation</li>' for id,phase in findings['receipts'])
    # Single HTML file, no external dependencies; scripts toggle views only.
    doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>R63E | Delta Lens, synthetic evaluation</title><style>
:root{{--paper:#eef0e9;--ink:#1c2732;--dark:#121f2b;--gold:#f3b847;--rust:#b24f3e;--muted:#b2c1ca}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.52 system-ui,-apple-system,sans-serif}}
header{{background:var(--dark);color:#fff;padding:30px max(5vw,20px);border-bottom:7px solid var(--gold)}}h1{{font-size:clamp(27px,4vw,47px);line-height:1.12;margin:12px 0}}
p{{max-width:840px}}.kicker{{font:700 13px/1.3 monospace;letter-spacing:.13em;color:var(--gold)}}main{{max-width:1180px;padding:26px 20px 80px;margin:auto}}
nav{{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:25px}}button{{font:inherit;font-weight:750;border:2px solid var(--dark);background:transparent;color:var(--dark);padding:10px 18px;cursor:pointer;border-radius:8px}}
button[aria-pressed="true"]{{background:var(--dark);color:white}}:focus-visible{{outline:3px solid #b24f3e;outline-offset:4px}}
.dashboard{{display:grid;grid-template-columns:1.6fr 1fr;gap:18px}}.tile{{padding:24px;border-radius:13px;background:white;box-shadow:0 3px 16px #0b243118}}
.tile h2{{font-size:21px;margin:0 0 12px}}.tile ul{{margin:0;padding-left:21px}}.tile li{{margin:10px 0}}small{{display:block;color:#486070}}
.flag{{background:#fde7a9;color:#4e3400;border-radius:4px;padding:2px 7px;font:800 12px monospace;margin-right:12px}}.warning{{border-left:7px solid var(--rust)}}.hero{{border-left:7px solid var(--gold)}}
.metric{{font-weight:850;font-size:42px;line-height:1}}.sub{{font-size:14px;color:#4b6372}}.tablewrap{{overflow:auto;max-height:580px}}table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #cbd4d1;padding:9px;text-align:left}}th{{position:sticky;top:0;background:white}}[hidden]{{display:none!important}}
@media(max-width:700px){{.dashboard{{grid-template-columns:1fr}}}}@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important;transition:none!important}}}}
</style></head><body><header><div class="kicker">R63E / EXPERIMENT / SYNTHETIC ONLY</div><h1>Semester Flight Recorder</h1>
<p>Instead of a soothing “nothing due” screen, replay what changed, what could not be checked, and what proof is still missing. No real Classroom account or student data was accessed for this demo.</p></header>
<main><nav aria-label="Compare prototype modes"><button id="b-radar" aria-pressed="true" aria-controls="radar">Flight recorder</button><button id="b-todo" aria-pressed="false" aria-controls="todo">Conventional to-do</button></nav>
<section id="radar" class="dashboard" aria-label="Change and exception lens">
<div class="tile hero"><h2>Changes worth reviewing</h2><p class="sub">Source-version changes, not new-model recommendations</p><ul>{events}</ul></div>
<div class="tile warning" role="status"><h2>No all-clear is justified</h2><div class="metric">{len(findings['unresolved'])}</div><p>Source channels blocked or stale; 40 channels planned across 8 courses.</p><ul>{gaps}</ul></div>
<div class="tile"><h2>Status collisions</h2><ul>{conflicts}</ul><p class="sub">Never collapse mismatched states into “done.”</p></div>
<div class="tile"><h2>Receipt gap</h2><ul>{receipts}</ul><p class="sub">An upload by a teammate or local draft is not server-confirmed turn-in.</p></div>
</section>
<section id="todo" hidden aria-label="Standard checklist"><div class="tile"><h2>Classwork list</h2><p class="sub">This deliberately naive competitor only shows formal cards. Hidden Stream prose and PDF milestones vanish.</p>
<div class="tablewrap"><table><thead><tr><th>Course</th><th>Task</th><th>Source</th><th>Status</th></tr></thead><tbody>{rows([w for w in findings['work'] if w[3]=='formal'])}</tbody></table></div></div></section>
<p class="sub">Designed for evidence testing only. Synthetic data reproduces category counts, not confidential titles, dates, teachers, or grades. Keyboard: Tab + Enter/Space.</p></main>
<script>const modes={{radar:document.getElementById('radar'),todo:document.getElementById('todo')}};for(const mode of ['radar','todo']){{document.getElementById('b-'+mode).addEventListener('click',()=>{{for(const x of ['radar','todo']){{modes[x].hidden=x!==mode;document.getElementById('b-'+x).setAttribute('aria-pressed',String(x===mode));}}}});}}</script></body></html>'''
    Path(output).write_text(doc,encoding='utf8')

class SyntheticTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.file=Path(self.temp.name)/'study.sqlite3'
        self.ledger=Ledger(self.file)
    def tearDown(self):
        self.ledger.close(); self.temp.cleanup()
    def test_fixture_counts(self):
        data=synthetic_fixture()
        self.assertEqual(48,sum(x['channel']=='formal' for x in data))
        self.assertEqual(14,sum(x['status']=='missing' for x in data))
        self.assertEqual(1,sum(x['channel']=='stream' for x in data))
        self.assertEqual(2,sum(x['channel']=='pdf' for x in data))
    def test_repoll_not_an_event(self):
        item=synthetic_fixture()[0]
        self.assertTrue(self.ledger.observe('A',item))
        self.assertFalse(self.ledger.observe('A',item))
        self.assertEqual(1,len(self.ledger.findings('A')['events']))
    def test_edits_recorded(self):
        item=synthetic_fixture()[0]; self.ledger.observe('A',item)
        self.ledger.observe('A',{**item,'fingerprint':'teacher correction 2'})
        self.assertEqual('CHANGED',self.ledger.findings('A')['events'][0][2])
    def test_missing_coverage_prevents_all_clear(self):
        for c in COURSES:
            for channel in CHANNELS: self.ledger.cover('A',c,channel,'checked')
        self.assertTrue(self.ledger.findings('A')['full'])
        self.ledger.cover('A',COURSES[0],'stream','blocked')
        self.assertFalse(self.ledger.findings('A')['full'])
    def test_unknown_sources_not_silent_empty(self):
        self.assertFalse(self.ledger.findings('A')['full'])
    def test_status_collision_stays_visible(self):
        self.ledger.set_claim('A','f09','card','missing')
        self.ledger.set_claim('A','f09','detail','turned_in')
        self.assertEqual([('f09',)],self.ledger.findings('A')['conflicts'])
    def test_upload_not_confirmation(self):
        self.ledger.receipt('A','f21','uploaded_unverified')
        self.assertEqual([('f21','uploaded_unverified')],self.ledger.findings('A')['receipts'])
        self.ledger.receipt('A','f21','confirmed')
        self.assertEqual([],self.ledger.findings('A')['receipts'])
    def test_accounts_are_isolated(self):
        self.ledger.observe('A',synthetic_fixture()[0])
        self.assertEqual([],self.ledger.findings('B')['events'])
    def test_recovery_after_restart(self):
        self.ledger.observe('A',synthetic_fixture()[0]); self.ledger.close()
        self.ledger=Ledger(self.file)
        self.assertEqual(1,len(self.ledger.findings('A')['work']))
    def test_accessible_comparison_view(self):
        out=Path(self.temp.name)/'demo.html'
        render(demo(Path(self.temp.name)/'demo.db'),out)
        contents=out.read_text()
        self.assertIn('aria-pressed',contents)
        self.assertIn('id="radar"',contents)
        self.assertIn('id="todo" hidden',contents)
        self.assertNotIn('classroom.google.com',contents)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--test',action='store_true')
    p.add_argument('--output',default='R63E_delta_lens.html')
    a=p.parse_args()
    if a.test:
        unittest.main(argv=['r63e','-v'])
    else:
        result=demo(':memory:'); render(result,a.output)
        print(f'Wrote {a.output} | {len(result["work"])} synthetic items | {len(result["unresolved"])} coverage gaps | {len(result["conflicts"])} status conflicts | {len(result["receipts"])} unconfirmed receipts')

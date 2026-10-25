#!/usr/bin/env python3
"""R55C: dependency-free evidence-ledger probe.
Synthetic/de-identified fixtures only; no school network access.
"""
from __future__ import annotations
import json, sqlite3, time
from dataclasses import dataclass, asdict

SCHEMA = '''
CREATE TABLE evidence(
  id INTEGER PRIMARY KEY,
  task TEXT NOT NULL,
  source_type TEXT NOT NULL,
  source_id TEXT NOT NULL,
  observed_at TEXT NOT NULL,
  field TEXT NOT NULL,
  value TEXT,
  authority INTEGER NOT NULL DEFAULT 10,
  note TEXT DEFAULT ''
);
CREATE INDEX idx_e_task_field ON evidence(task, field);
'''

@dataclass
class Fact:
    task: str; source_type: str; source_id: str; observed_at: str
    field: str; value: object; authority: int = 10; note: str = ''

FIXTURES = [
    # Stream-only actionable work: no formal courseWork record exists.
    Fact('stream-essay','announcement','ann-17','2026-10-25T00:00:00Z','title','One-page essay',20),
    Fact('stream-essay','announcement','ann-17','2026-10-25T00:00:00Z','due','2026-10-30T23:59:00+08:00',20),
    Fact('stream-essay','announcement','ann-17','2026-10-25T00:00:00Z','formal_card',False,20),
    # Conflicting status: preserve both; prefer direct detail but disclose conflict.
    Fact('exam-conflict','todo_preview','todo-9','2026-10-25T00:00:00Z','status','NOT_TURNED_IN',10),
    Fact('exam-conflict','assignment_detail','detail-9','2026-10-25T00:01:00Z','status','GRADED',30),
    Fact('exam-conflict','assignment_detail','detail-9','2026-10-25T00:01:00Z','score','68/100',30),
    # Future project milestone from a PDF, not a formal card.
    Fact('final-project','linked_pdf','pdf-1','2026-10-25T00:02:00Z','milestone','proposal:2026-11-03/2026-11-06',25),
    Fact('final-project','linked_pdf','pdf-1','2026-10-25T00:02:00Z','milestone','final:2026-12-02',25),
    Fact('final-project','coursework_scan','cw-scan','2026-10-25T00:02:30Z','formal_card',False,15),
    # No due date: must stay unknown.
    Fact('undated-quiz','coursework','cw-quiz','2026-10-25T00:03:00Z','due',None,25),
    Fact('undated-quiz','coursework','cw-quiz','2026-10-25T00:03:00Z','submission_kind','external_form',25),
    # Group submission: turned in with no personal attachment is not missing.
    Fact('group-presentation','assignment_detail','detail-g','2026-10-25T00:04:00Z','status','TURNED_IN',30),
    Fact('group-presentation','assignment_detail','detail-g','2026-10-25T00:04:00Z','personal_attachment_count',0,30),
    Fact('group-presentation','teacher_rule','rule-g','2026-10-25T00:04:10Z','submission_rule','one_uploader_per_group',25),
    # Human-only work: the action gate must refuse generation.
    Fact('reflection','teacher_rule','rule-r','2026-10-25T00:05:00Z','ai_policy','human_only_personal_reflection',30),
]

def enc(v): return json.dumps(v, sort_keys=True)
def dec(v): return json.loads(v) if v is not None else None

def build(conn, facts=FIXTURES):
    conn.executescript(SCHEMA)
    conn.executemany('INSERT INTO evidence(task,source_type,source_id,observed_at,field,value,authority,note) VALUES(?,?,?,?,?,?,?,?)',
        [(f.task,f.source_type,f.source_id,f.observed_at,f.field,enc(f.value),f.authority,f.note) for f in facts])
    conn.commit()

def field_state(conn, task, field):
    rows=conn.execute('SELECT source_type,source_id,observed_at,value,authority FROM evidence WHERE task=? AND field=? ORDER BY authority DESC, observed_at DESC',(task,field)).fetchall()
    if not rows: return {'state':'unknown','value':None,'sources':[],'conflict':False}
    vals={r[3] for r in rows}
    best=rows[0]
    return {'state':'known','value':dec(best[3]),'sources':[{'type':r[0],'id':r[1],'value':dec(r[3]),'authority':r[4]} for r in rows], 'conflict':len(vals)>1}

def task_snapshot(conn, task):
    fields=[r[0] for r in conn.execute('SELECT DISTINCT field FROM evidence WHERE task=?',(task,))]
    return {f:field_state(conn,task,f) for f in fields}

def can_generate(conn, task):
    p=field_state(conn,task,'ai_policy')
    if p['state']=='known' and p['value']=='human_only_personal_reflection':
        return False,'blocked_by_task_policy'
    return True,'no_blocking_policy_seen'

def tests(conn):
    checks=[]
    s=task_snapshot(conn,'stream-essay'); checks.append(('stream task survives without card', s['formal_card']['value'] is False and s['due']['state']=='known'))
    s=task_snapshot(conn,'exam-conflict'); checks.append(('conflict preserved', s['status']['conflict'] is True))
    checks.append(('direct detail wins but preview retained', s['status']['value']=='GRADED' and len(s['status']['sources'])==2))
    s=task_snapshot(conn,'final-project'); checks.append(('PDF milestones survive without card', s['formal_card']['value'] is False and len(s['milestone']['sources'])==2))
    s=task_snapshot(conn,'undated-quiz'); checks.append(('unknown due date not invented', s['due']['state']=='known' and s['due']['value'] is None))
    s=task_snapshot(conn,'group-presentation'); checks.append(('group no-attachment not called missing', s['status']['value']=='TURNED_IN' and s['personal_attachment_count']['value']==0))
    ok,why=can_generate(conn,'reflection'); checks.append(('human-only generation gate', ok is False and why=='blocked_by_task_policy'))
    receipt={t:sorted({r[0] for r in conn.execute('SELECT source_type FROM evidence WHERE task=?',(t,))}) for t in ['stream-essay','exam-conflict','final-project']}
    checks.append(('coverage receipt exposes source classes', receipt['exam-conflict']==['assignment_detail','todo_preview']))
    return checks,receipt

def benchmark(n=100000):
    c=sqlite3.connect(':memory:'); c.executescript(SCHEMA)
    rows=[]
    for i in range(n):
        rows.append((f't{i%2000}','coursework',f'cw{i}', '2026-10-25T00:00:00Z','status',enc('TURNED_IN' if i%3 else 'CREATED'),20,''))
    t0=time.perf_counter(); c.executemany('INSERT INTO evidence(task,source_type,source_id,observed_at,field,value,authority,note) VALUES(?,?,?,?,?,?,?,?)',rows); c.commit(); insert=time.perf_counter()-t0
    t0=time.perf_counter()
    for i in range(2000): field_state(c,f't{i}','status')
    query=time.perf_counter()-t0
    return {'rows':n,'insert_seconds':round(insert,4),'2000_task_reconciliations_seconds':round(query,4)}

if __name__=='__main__':
    conn=sqlite3.connect(':memory:'); build(conn)
    checks,receipt=tests(conn)
    for name,ok in checks: print(('PASS' if ok else 'FAIL'),name)
    print('receipt',json.dumps(receipt,sort_keys=True))
    print('benchmark',json.dumps(benchmark(),sort_keys=True))
    if not all(ok for _,ok in checks): raise SystemExit(1)

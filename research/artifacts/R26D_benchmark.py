#!/usr/bin/env python3
"""R26D 2026-10-25: anonymized, stdlib-only information-boundary benchmark.
No network, credentials, student data, AI model, LMS writes, or paid services.
Run: python R26D_benchmark.py --out /tmp/R26D
"""
import argparse, hashlib, json, pathlib, sqlite3, tempfile
from copy import deepcopy
from datetime import datetime, timezone

COUNTS = [20, 3, 2, 9, 5, 9, 0, 0] # 48: observed aggregate counts only
MISSING = [4, 0, 1, 4, 2, 3, 0, 0] # 14, spread across five courses
DATE = "2026-10-25"

def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))

def hash_obj(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()

def fixture():
    courses = [f"Course {chr(65+i)}" for i in range(8)]
    tasks = []
    sources = []
    for ci, (n, miss) in enumerate(zip(COUNTS, MISSING)):
        cards = []
        for j in range(1, n+1):
            name = f"A{ci+1}-{j:02d}"
            item = {"id": name, "course": courses[ci], "origin": "formal_card",
                    "title": f"Synthetic coursework {j}", "display_status": "missing" if j<=miss else "assigned",
                    "due": "2026-11-04" if j%7 else None, "evidence": f"classwork/{ci+1}/{j}"}
            if ci==0 and j==1:
                item.update({"todo_status": "not_turnedin", "detail_status": "graded",
                             "status_conflict": True})
            if ci==0 and j==2:
                item.update({"teacher_rule": "personal handwritten reflection; no AI-authored content"})
            if ci==5 and j==2:
                item.update({"detail_status": "turned_in", "submitter": "teammate",
                             "own_attachment": False, "submission_destination": "group_shared"})
            cards.append(item)
        # Explicitly paginate each nonempty course into ≤12-item pages.
        pages=[cards[k:k+12] for k in range(0,len(cards),12)] or [[]]
        sources.append({"id": f"{courses[ci]}:classwork", "kind":"classwork", "status":"ok",
                        "pages": [{"items": p, "next": str(z+1) if z<len(pages)-1 else None}
                                  for z,p in enumerate(pages)]})
        announcements = []
        if ci == 5:
            announcements.append({"id":"S-01", "course":courses[ci],"origin":"stream",
                                  "title":"One-page analysis from announcement", "due":"2026-10-30",
                                  "evidence":"stream/6/post1", "teacher_rule":"student-authored essay"})
        sources.append({"id":f"{courses[ci]}:stream", "kind":"stream", "status":"ok",
                        "pages":[{"items":announcements, "next":None}]})
    milestones = [
        ("M-01", "Ranked research proposals; requires teacher approval", "2026-11-06", []),
        ("M-02", "Consultation and outline", "2026-11-09", ["M-01"]),
        ("M-03", "Introduction and method draft", "2026-11-16", ["M-02"]),
        ("M-04", "Revised analyses", "2026-11-23", ["M-03"]),
        ("M-05", "Final research artifacts", "2026-12-02", ["M-04"]),
        ("M-06", "Oral defense", "2026-12-10", ["M-05"]),
    ]
    sources.append({"id":"Course D:project_pdf", "kind":"attachment_pdf", "status":"ok", "pages":[{
        "items": [{"id":id_, "course":"Course D","origin":"attachment_pdf", "title":title,
                   "due":due,"depends_on":deps,"evidence":f"pdf/course-d/{id_}"}
                  for id_,title,due,deps in milestones],"next":None}]})
    sources.append({"id":"Course C:linked_pdf", "kind":"attachment_pdf", "status":"permission_or_unresolvable",
                    "pages":[],"error":"403/404 ambiguity; count unknown"})
    tasks=[v for s in sources for p in s['pages'] for v in p['items']]
    fixture={"metadata":{"scenario":"R26D synthetic reconstruction of structural risks, NOT real LMS export",
                          "date":DATE,"classes":8,"formal_count":48,"formal_missing":14,
                          "gold_tasks":55,"gold_unknown_content":True,
                          "synthetic_gold_task_ids": [x['id'] for x in tasks]},
             "sources":sources,
             "evaluation_notes":["Teacher identities, real links, grades and original text intentionally excluded.",
                                 "All gold tasks visible in accessible fixture sources; inaccessible PDF may contain additional work.",
                                 "Known labels by construction; does not measure semantic extraction by models."]}
    return fixture

def scan(fx, allowed, page_limit=None):
    found={}; ledger=[]
    for source in fx['sources']:
        if source['kind'] not in allowed: continue
        if source['status']!='ok':
            ledger.append({"source":source['id'],"coverage":"blocked", "reason":source['error']})
            continue
        i=0
        while i < len(source['pages']):
            if page_limit is not None and i >= page_limit:
                ledger.append({"source":source['id'],"coverage":"partial_page", "reason":"cursor not followed"})
                break
            page=source['pages'][i]
            for item in page['items']:
                if item['id'] in found:
                    raise ValueError("collision should not be silently resolved")
                found[item['id']]=deepcopy(item)
            if page['next'] is None:
                ledger.append({"source":source['id'],"coverage":"checked_all_pages", "reason":"terminal cursor"})
                break
            i=int(page['next'])
    return found, ledger

def all_clear(ledger):
    # This only permits an all-clear CLAIM when every selected source was checked.
    # It never says there is no work, merely that the scan has complete coverage.
    return bool(ledger) and all(x['coverage']=='checked_all_pages' for x in ledger)

def status_claims(found):
    output={}
    for id_, x in found.items():
        if x.get('status_conflict'):
            output[id_]='conflict_review'
        elif x.get('detail_status')=='turned_in' and x.get('submitter')=='teammate':
            output[id_]='team_receipt_review'  # not an individual file obligation
        else:
            output[id_]=x['display_status'] if 'display_status' in x else 'milestone'
    return output

def impact_graph(tasks, seed):
    children={}
    for t in tasks.values():
        for pred in t.get('depends_on',[]): children.setdefault(pred,[]).append(t['id'])
    seen={seed}; pending=[seed]
    while pending:
        for id_ in children.get(pending.pop(),[]):
            if id_ not in seen:
                seen.add(id_); pending.append(id_)
    return sorted(seen)

def event_recovery(tmp):
    db=pathlib.Path(tmp)/'events.sqlite'
    if db.exists(): db.unlink()  # deterministic reruns in the chosen output directory
    con=sqlite3.connect(db)
    con.executescript('CREATE TABLE IF NOT EXISTS inbox(event_id TEXT PRIMARY KEY, payload_hash TEXT); '
                      'CREATE TABLE IF NOT EXISTS state(k TEXT PRIMARY KEY,v TEXT NOT NULL);')
    payload={"id":"M-03","new_due":"2026-11-18"}
    key=hash_obj(payload)
    # Inject a failure after one write; SQLite rollback must preserve old state.
    try:
        with con:
            con.execute('INSERT INTO inbox(event_id,payload_hash) VALUES (?,?)',('teacher_revision_1',key))
            con.execute('INSERT OR REPLACE INTO state VALUES (?,?)',('M-03',payload['new_due']))
            raise RuntimeError('simulated process interruption inside transaction')
    except RuntimeError:
        pass
    crash_rolled_back=con.execute('SELECT COUNT(*) FROM inbox').fetchone()[0]==0 and con.execute('SELECT COUNT(*) FROM state').fetchone()[0]==0
    con.close()
    # Fresh session, replay the same event twice; idempotent receipt and state.
    con=sqlite3.connect(db)
    accepted=[]
    for _ in range(2):
        with con:
            cur=con.execute('INSERT OR IGNORE INTO inbox(event_id,payload_hash) VALUES (?,?)',('teacher_revision_1',key))
            if cur.rowcount: con.execute('INSERT OR REPLACE INTO state VALUES (?,?)',('M-03',payload['new_due']))
            accepted.append(bool(cur.rowcount))
    row=con.execute('SELECT v FROM state WHERE k=?',('M-03',)).fetchone()
    count=con.execute('SELECT COUNT(*) FROM inbox').fetchone()[0]
    con.close()
    return {"crash_rollback":crash_rolled_back,"accepted_once_then_duplicate":accepted==[True,False],
            "unique_event_receipts":count, "recovered_due":row[0] if row else None}

def run(outdir):
    out=pathlib.Path(outdir);out.mkdir(parents=True,exist_ok=True)
    fx=fixture(); gold=set(fx['metadata']['synthetic_gold_task_ids'])
    formal, fl=scan(fx, {'classwork'})
    partial, pl=scan(fx, {'classwork','stream','attachment_pdf'}, page_limit=1)
    deep, dl=scan(fx, {'classwork','stream','attachment_pdf'})
    assert len(gold)==55 and len(formal)==48 and sum(x['display_status']=='missing' for x in formal.values())==14
    assert len(partial)==47 and len(deep)==55, (len(partial),len(deep))
    assert len(dl)==18 and sum(x['coverage']=='blocked' for x in dl)==1
    assert len([x for x in pl if x['coverage']=='partial_page'])==1  # Course A has >12 cards
    claim=status_claims(deep)
    assert claim['A1-01']=='conflict_review' and claim['A6-02']=='team_receipt_review'
    assert impact_graph(deep, 'M-03')==['M-03','M-04','M-05','M-06']
    recovery=event_recovery(out)
    assert recovery['crash_rollback'] and recovery['accepted_once_then_duplicate'] and recovery['unique_event_receipts']==1
    summary={"run_date":DATE,"environment":"Python stdlib, offline, local fixture, no model, no LMS connection",
             "oracle_recall":{"formal_only":{"found":len(gold & formal.keys()),"gold":55},
                              "multi_source_first_page_only":{"found":len(gold & partial.keys()),"gold":55},
                              "multi_source_complete_pages":{"found":len(gold & deep.keys()),"gold":55}},
             "coverage":{"source_channels":len(dl),"checked":sum(x['coverage']=='checked_all_pages' for x in dl),
                          "blocked":sum(x['coverage']=='blocked' for x in dl),
                          "safe_all_clear":all_clear(dl),"unseen_tasks_in_blocked_source":"unknown"},
             "synthetic_status_conflicts_found":sum(v=='conflict_review' for v in claim.values()),
             "synthetic_team_acknowledgements_flagged":sum(v=='team_receipt_review' for v in claim.values()),
             "changed_M03_invalidation":impact_graph(deep,'M-03'),
             "recovery":recovery,
             "checks":"PASS", "interpretation":"Structural regression tests only; recall is upper bound with hand-labeled machine-readable tasks, not ML quality."}
    (out/'R26D_fixture.json').write_text(json.dumps(fx,indent=2,ensure_ascii=False)+'\n')
    (out/'R26D_log.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(summary,indent=2))
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',default='./R26D_output');args=parser.parse_args();run(args.out)

#!/usr/bin/env python3
"""R26E: zero-network, privacy-safe synthetic obligation replay.
Run: python3 R26E_replay.py
This tests an evidence/coverage contract, NOT semantic extraction or a live LMS.
"""
import copy
import json
import tempfile
from pathlib import Path

CHANNELS = ('coursework', 'stream', 'document', 'submission')

def fixture():
    # Eight synthetic courses; intentionally shaped like (not copied from) one dated student inventory.
    sources = []
    for course in range(8):
        count = [20, 3, 2, 9, 5, 9, 0, 0][course]
        first = sum([20, 3, 2, 9, 5, 9, 0, 0][:course])
        coursework = [dict(id=f'F{first+i:02d}', binds=True, type='formal',
                           status='missing' if first+i < 14 else 'assigned')
                      for i in range(count)]
        sources.append(dict(id=f'C{course}-coursework', channel='coursework',
                            revision=1, complete=True, records=coursework))
        stream = []
        if course == 5:
            stream = [dict(id='S1', binds=True, type='stream_only', status='assigned'),
                      dict(id='X1', binds=False, type='quoted_example'),
                      dict(id='X2', binds=False, type='rescinded_notice')]
        sources.append(dict(id=f'C{course}-stream', channel='stream',
                            revision=1, complete=True, records=stream))
        docs = []
        if course == 3:
            docs = [dict(id=f'P{i}', binds=True, type='future_milestone',
                         status='planned', due=f'week-{i}') for i in range(1, 4)]
        sources.append(dict(id=f'C{course}-document', channel='document',
                            revision=1, complete=True, records=docs))
        sources.append(dict(id=f'C{course}-submission', channel='submission',
                            revision=1, complete=True, records=[]))
    # Contradictory statuses and group-only upload lack a user's verified turn-in receipt.
    source = next(s for s in sources if s['id']=='C0-submission')
    source['records'] = [dict(id='F01', binds=False, status='turned_in', evidence='detail'),
                         dict(id='F16', binds=False, status='turned_in', evidence='teammate_upload')]
    return sources

def analyze(sources, prior=None):
    prior = prior or {}
    observations = {}
    records = {}
    for src in sources:
        for r in src['records']:
            if r.get('binds'):
                task = records.setdefault(r['id'], dict(id=r['id'], type=r['type'],
                    status=[], evidence=[], due=r.get('due'), needs_review=False))
                task['status'].append(r.get('status', 'unknown'))
                task['evidence'].append(src['id'])
                if r['id'] in prior and prior[r['id']].get('source_revision') != src['revision']:
                    task['needs_review'] = True
                task['source_revision'] = src['revision']
            elif 'status' in r and r['id'].startswith('F'):
                observations.setdefault(r['id'], []).append(r)
    for task_id, extra in observations.items():
        if task_id not in records:
            continue
        task = records[task_id]
        task['status'] += [x['status'] for x in extra]
        if len(set(task['status'])) > 1 or any(x.get('evidence')=='teammate_upload' for x in extra):
            task['needs_review'] = True
    problems = [s['id'] for s in sources if not s['complete'] or s.get('error')]
    return dict(tasks=records, coverage_complete=not problems,
                incomplete_sources=problems, unresolved=[t['id'] for t in records.values()
                 if t['needs_review']],
                may_say_all_clear=(not problems and all(
                    t['status']==['turned_in'] and not t['needs_review'] for t in records.values())))

def baseline(sources):
    return {r['id'] for s in sources if s['channel']=='coursework' for r in s['records']
            if r.get('binds')}

def run():
    src=fixture()
    full=analyze(src)
    known={f'F{i:02d}' for i in range(48)} | {'S1', 'P1', 'P2', 'P3'}
    discovered=set(full['tasks'])
    assert discovered == known, (known - discovered, discovered - known)
    assert len(baseline(src))==48 and len(discovered)==52
    assert sum(t['status'][0]=='missing' for t in full['tasks'].values())==14
    assert 'X1' not in discovered and 'X2' not in discovered
    assert {'F01','F16'} <= set(full['unresolved'])
    assert not full['may_say_all_clear']
    tests=['48 formal plus 4 non-card synthetic obligations',
           '14 status labels retained without inference',
           'quoted/example and rescinded notice are not tasks',
           'conflicting status and teammate upload held for review']
    blocked=copy.deepcopy(src)
    doc=next(s for s in blocked if s['id']=='C3-document')
    doc['complete']=False; doc['error']='403 denied'; doc['records']=[]
    missing=analyze(blocked)
    assert not missing['coverage_complete'] and not missing['may_say_all_clear']
    assert missing['incomplete_sources']==['C3-document']
    assert len(missing['tasks'])==49
    tests.append('403 document => incomplete, 49 observed, no false all-clear')
    paged=copy.deepcopy(src)
    next(s for s in paged if s['id']=='C5-stream')['complete']=False
    assert not analyze(paged)['may_say_all_clear']
    tests.append('unconsumed nextPageToken => no all-clear')
    amended=copy.deepcopy(src)
    amend=next(s for s in amended if s['id']=='C3-document')
    amend['revision']=2
    amend['records'][0]['due']='week-0'
    changed=analyze(amended, full['tasks'])
    assert changed['tasks']['P1']['due']=='week-0'
    assert {'P1', 'P2','P3'} <= set(changed['unresolved'])
    tests.append('edited document revision invalidates previously cached evidence')
    empty=copy.deepcopy(src)
    for s in empty: s['records']=[]
    assert analyze(empty)['may_say_all_clear']
    empty[0]['complete']=False
    assert not analyze(empty)['may_say_all_clear']
    tests.append('empty oracle can clear ONLY with complete declared coverage')
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'snapshot.json'; p.write_text(json.dumps(full),encoding='utf-8')
        rebooted=json.loads(p.read_text(encoding='utf-8'))
        assert rebooted==full
    tests.append('JSON ledger survives local process restart byte-independent')
    out=dict(kind='synthetic_contract_test', date='2026-10-25', courses=8,
       formal=48, missing_labels=14, latent_obligations=4,
       oracle_total=52, formal_only_recall='48/52',
       declared_multi_surface_recall='52/52',
       decoy_false_positives=0, denied_doc_observed='49/52 (not a completeness claim)',
       checks_passed=len(tests), tests=tests,
       warning='Synthetic ground truth and binding flags supplied: NOT NLP performance, real LMS recall, or authorized-account verification.')
    print(json.dumps(out,indent=2))

if __name__=='__main__': run()
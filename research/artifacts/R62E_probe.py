#!/usr/bin/env python3
"""R62E: offline, synthetic coverage-first LMS evidence compiler; stdlib only.
Not an LMS connector, text extractor, auth client, or human validation.
Run: python R62E_probe.py  (assertions + synthetic JSON trace)
"""
from dataclasses import dataclass, asdict
from collections import defaultdict
import json

@dataclass(frozen=True)
class Coverage:
    provider: str
    course: str
    channel: str
    identity: str
    pages_exhausted: bool
    state: str = 'ok'  # ok, denied, stale, not_checked

@dataclass(frozen=True)
class Witness:
    provider: str
    course: str
    channel: str
    native_id: str
    span: str
    label: str
    kind: str  # formal, candidate, milestone, status
    due: str = ''
    refers_to: str = ''  # explicit provider-native target, NOT inferred from title
    status: str = ''
    audience: str = 'unknown'  # me, group, all, unknown
    rule: str = ''

def compile_evidence(coverages, witnesses, expected_identity):
    """Compiles source receipts; never turns an unobserved channel into evidence of absence."""
    scope = {(c.provider,c.course,c.channel):c for c in coverages}
    uncovered = [asdict(c) for c in coverages if c.state != 'ok' or not c.pages_exhausted or c.identity != expected_identity]
    keys = set(scope)
    buckets = defaultdict(list)
    for w in witnesses:
        k = (w.provider,w.course,w.channel)
        if k not in keys or scope[k].state != 'ok' or scope[k].identity != expected_identity:
            continue  # quarantine unauthenticated/unknown-source claims
        if not scope[k].pages_exhausted:
            uncovered.append({'source': k, 'state': 'partial_observation'})
        # Only an explicit refers_to may merge status/announcement into a native object.
        identity = w.refers_to or f'{w.channel}/{w.native_id}/{w.span}'
        buckets[(w.provider,w.course,identity)].append(w)
    tasks = []
    for (provider,course,identity), claims in sorted(buckets.items()):
        formal = any(w.kind == 'formal' for w in claims)
        due = sorted(set(w.due for w in claims if w.due))
        statuses = sorted(set(w.status for w in claims if w.status))
        rules = sorted(set(w.rule for w in claims if w.rule))
        audiences = sorted(set(w.audience for w in claims if w.audience != 'unknown'))
        # status is intentionally NOT interpreted as a submission receipt.
        conflicts = (['due_conflict'] if len(due)>1 else []) + (['status_conflict'] if len(statuses)>1 else [])
        tasks.append({'key': f'{provider}/{course}/{identity}', 'label': claims[0].label,
                      'tier': 'formal' if formal else 'review_candidate', 'due_claims':due,
                      'status_claims':statuses, 'audiences':audiences, 'rules':rules,
                      'conflicts':conflicts,
                      'evidence':[f'{w.channel}:{w.native_id}#{w.span}' for w in claims]})
    # A closed check is a claim per channel, not a universal absence guarantee.
    all_scoped = bool(coverages) and not uncovered
    return {'checked_scopes':len(scope), 'coverage_clear_for_declared_scopes':all_scoped,
            'uncovered':uncovered, 'tasks':tasks,
            'universal_all_clear':False}  # other channels may exist

def test():
    i='student-A'
    cov=[Coverage('classroom','c1','coursework',i,True),
         Coverage('classroom','c1','stream',i,True),
         Coverage('classroom','c1','pdf',i,True),
         Coverage('classroom','c1','submission',i,True),
         Coverage('canvas','c2','planner',i,True),
         Coverage('canvas','c2','announcements',i,False),
         Coverage('teams','c3','modules','student-B',True),
         Coverage('classroom','c1','drive',i,False,'denied')]
    w=[Witness('classroom','c1','coursework','a1','main','Project','formal','2026-11-03','a1',audience='group'),
       Witness('classroom','c1','stream','s1','p2','Stream-only essay','candidate','2026-10-30',audience='me',rule='student-authored'),
       Witness('classroom','c1','pdf','p1','page3','Proposal milestone','milestone','2026-11-06',audience='group'),
       Witness('classroom','c1','submission','sub1','state','Project','status',refers_to='a1',status='missing'),
       Witness('classroom','c1','coursework','a1','card-status','Project','status',refers_to='a1',status='assigned'),
       Witness('classroom','c1','stream','s2','edit','Project','candidate','2026-11-05',refers_to='a1'),
       Witness('canvas','c2','planner','a1','main','Project','formal','2026-11-03','a1'),
       Witness('canvas','c2','announcements','an2','p3','New quiz','candidate'),
       Witness('teams','c3','modules','m1','main','Wrong-account instruction','candidate'),
       Witness('classroom','c1','drive','d1','p1','Blocked attachment','candidate')]
    r=compile_evidence(cov,w,i)
    tasks=r['tasks']
    assert len(tasks)==5, tasks
    c1project=next(t for t in tasks if t['key']=='classroom/c1/a1')
    assert c1project['conflicts']==['due_conflict','status_conflict'],c1project
    assert len(c1project['evidence'])==4
    assert 'student-authored' in next(t for t in tasks if 'essay' in t['label'].lower())['rules']
    assert any(t['label']=='Proposal milestone' for t in tasks)
    assert next(t for t in tasks if t['key']=='canvas/c2/a1')['tier']=='formal'
    assert not any('Wrong-account' in t['label'] or 'Blocked attachment' in t['label']   for t in tasks)
    assert not r['coverage_clear_for_declared_scopes'] and not r['universal_all_clear']
    assert len(r['uncovered'])>=3
    assert any(t['label']=='New quiz' for t in tasks) # partial pages still yield observed items
    # Crucial falsification: no coverage list means NEVER "nothing left".
    assert not compile_evidence([],[],i)['coverage_clear_for_declared_scopes']
    # Same title and ID in different classes/providers must not coalesce.
    assert len([t for t in tasks if t['label']=='Project'])==2
    # Partial page is unknown, even when no task returned.
    partial=compile_evidence([Coverage('canvas','c4','planner',i,False)],[],i)
    assert not partial['coverage_clear_for_declared_scopes']
    # Empty but truly exhausted scope is only scoped-empty, not universal-empty.
    complete=compile_evidence([Coverage('canvas','c4','planner',i,True)],[],i)
    assert complete['coverage_clear_for_declared_scopes'] and not complete['universal_all_clear']
    # Same native ID with distinct student contexts must remain distinct.
    other=compile_evidence([Coverage('canvas','c5','planner',i,True)],
        [Witness('canvas','c5','planner','a1','main','Another student-scoped quiz','formal')],i)
    assert other['tasks'][0]['key']!='canvas/c2/a1'
    print('PASS: 15 deterministic invariants; synthetic fixtures only; no LMS calls')
    print(json.dumps(r,indent=2,sort_keys=True))

if __name__=='__main__': test()

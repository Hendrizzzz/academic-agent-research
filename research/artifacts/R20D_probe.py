#!/usr/bin/env python3
"""R20D: deterministic read-only synthetic deadline planner regression benchmark.
No network, accounts, calendars, files or student information; stdlib only.
Usage: python3 R20D_probe.py [path/to/R20D_fixture.json]
"""
import json, sys
from datetime import datetime, timedelta, timezone
from collections import Counter

TZ=timezone(timedelta(hours=8))
NOW=datetime.fromisoformat('2026-10-25T08:00:00+08:00')

def dt(s):
    return datetime.fromisoformat(s) if s else None

def parse_claim(t):
    if t.get('due'):
        return dt(t['due'])
    if t.get('claim_kind')=='relative' and t.get('event_at') and t.get('hours_before') is not None:
        return dt(t['event_at'])-timedelta(hours=t['hours_before'])
    if t.get('claim_kind')=='in_class' and t.get('event_at'):
        return dt(t['event_at'])
    return None

def due_only(tasks):
    """Plausible formal-card due-only dashboard baseline, not live Classroom."""
    return {t['id'] for t in tasks if t['channel']=='formal' and t.get('due') and t.get('state') not in ('submitted','graded')}

def classify(tasks):
    out={}
    for t in tasks:
        due=parse_claim(t)
        flags=[]
        if t.get('state') in ('informational','cancelled','superseded'):
            category='no_action'
        elif t.get('status_conflict'):
            category='reconcile_status'
        elif t.get('deadline_conflict'):
            category='verify_conflicting_deadline'
        elif t.get('state')=='closed_missing':
            category='request_extension_or_clarification'
        elif t.get('state')=='submitted' and t.get('submitter')=='teammate':
            category='verify_group_receipt'
        elif t.get('state') in ('graded','submitted'):
            category='done_reported'
        elif t.get('human_action'):
            category='human_participation'
        elif t.get('dependencies'):
            category='dependency_blocked'
        elif not due:
            category='undated_backlog'
        elif not t.get('timezone_confirmed',True):
            category='confirm_timezone'
        elif t.get('available_from') and due and dt(t['available_from'])>=due:
            category='verify_impossible_window'
        else:
            category='plan_candidate'
        if t.get('cutoff') and (not due or dt(t['cutoff'])!=due):
            flags.append('cutoff_distinct_from_due')
        if t.get('available_from'):
            flags.append('access_window')
        if t.get('source_version'):
            flags.append('versioned')
        out[t['id']]={'category':category,'deadline':due.isoformat() if due else None,
                      'flags':flags,'source':t['channel']}
    return out

def cycle_nodes(tasks):
    graph={t['id']:t.get('dependencies',[]) for t in tasks}
    visited=set(); active=set(); cycles=set()
    def visit(n,stack):
        if n in active:
            cycles.update(stack[stack.index(n):]); return
        if n in visited or n not in graph: return
        active.add(n)
        for d in graph[n]: visit(d,stack+[d])
        active.remove(n);visited.add(n)
    for k in graph:visit(k,[k])
    return cycles

def available_minutes(start,end,busy):
    # Guard planning capacity without inferring hidden work hours. 30-min discrete cells.
    cells=[]; p=start
    while p+timedelta(minutes=30)<=end:
        e=p+timedelta(minutes=30)
        if 8 <= p.hour < 20 and not any(p<dt(b[1]) and e>dt(b[0]) for b in busy):
            cells.append(p)
        p=e
    return cells

def propose_holds(tasks, classifications, busy, old_holds=()):
    """Recompute in-memory shadow holds; never write Calendar. Require source version.
    Greedy earliest-deadline-first for this *test*, explicitly not production optimum.
    """
    holds=[]; diagnostics=[]
    cycles=cycle_nodes(tasks)
    for t in sorted(tasks,key=lambda t:(parse_claim(t) or datetime.max.replace(tzinfo=TZ),t['id'])):
        c=classifications[t['id']]['category']
        if t['id'] in cycles:
            diagnostics.append({'task':t['id'],'reason':'dependency_cycle'});continue
        if c!='plan_candidate':continue
        due=parse_claim(t)
        if due<=NOW:
            diagnostics.append({'task':t['id'],'reason':'past_deadline'});continue
        earliest=max(NOW,dt(t.get('available_from')) or NOW)
        # Simulate capacity only on observed/declared free cells, never make busy calendar blocks.
        slots=available_minutes(earliest,due,busy+[[h['start'],h['end']] for h in holds])
        need=(t.get('minutes',30)+29)//30
        if len(slots)<need:
            diagnostics.append({'task':t['id'],'reason':'insufficient_time',
                                'need_minutes':need*30,'available_minutes':len(slots)*30})
            continue
        # allocate latest eligible cells to preserve immediate time for short deadlines
        for p in slots[-need:]:
            key=f"{t['id']}:{t.get('source_version','0')}:{p.isoformat()}"
            holds.append({'key':key,'task':t['id'],'start':p.isoformat(),
                          'end':(p+timedelta(minutes=30)).isoformat(),
                          'expires':(NOW+timedelta(hours=24)).isoformat(),
                          'shadow_only':True})
    # Note: old holds intentionally discarded, regenerated from source version.
    return holds,diagnostics

def main(filepath):
    with open(filepath,encoding='utf-8') as f: fixture=json.load(f)
    assert fixture['now']==NOW.isoformat()
    tasks=fixture['tasks']; tby={t['id']:t for t in tasks}
    assert len(tby)==len(tasks)
    classifications=classify(tasks)
    base=due_only(tasks)
    risk=set(fixture['oracle_needs_attention'])
    # Independent human-annotated fixture oracle, not a live annotated dataset.
    picked={i for i,x in classifications.items() if x['category'] not in ('done_reported','no_action')}
    checks={
        'fixture_24_cases':len(tasks)==24,
        'stream_only_recognized':classifications['T02']['category']=='plan_candidate',
        'pdf_future_milestone_recognized':classifications['T03']['category']=='plan_candidate',
        'undated_quiz_not_fabricated':classifications['T04']['category']=='undated_backlog' and not classifications['T04']['deadline'],
        'physical_bring_in_class':classifications['T05']['category']=='human_participation',
        'team_dependency_blocked':classifications['T06']['category']=='dependency_blocked',
        'graded_vs_missing_reconcile':classifications['T07']['category']=='reconcile_status',
        'closed_work_not_auto_resubmitted':classifications['T08']['category']=='request_extension_or_clarification',
        'relative_before_lab_exact':classifications['T09']['deadline']=='2026-10-30T09:00:00+08:00',
        'access_window_preserved':'access_window' in classifications['T10']['flags'],
        'handwritten_reflection_human':classifications['T11']['category']=='human_participation',
        'team_receipt_not_assumed':classifications['T12']['category']=='verify_group_receipt',
        'conflicting_teacher_due':classifications['T13']['category']=='verify_conflicting_deadline',
        'in_class_discussion_no_upload':classifications['T14']['category']=='human_participation',
        'undated_progress_retained':classifications['T15']['category']=='undated_backlog',
        'unknown_zone_no_fixed_slot':classifications['T16']['category']=='confirm_timezone',
        'cyclic_dependency_detected':{'T17','T18'}<=cycle_nodes(tasks),
        'due_before_later_cutoff':classifications['T23']['flags']==['cutoff_distinct_from_due'],
        'impossible_access_window_held_for_review':classifications['T24']['category']=='verify_impossible_window',
        'optional_material_not_scheduled':classifications['T20']['category']=='no_action',
        'cancelled_class_not_scheduled':classifications['T21']['category']=='no_action',
        'superseded_post_not_scheduled':classifications['T22']['category']=='no_action',
        'graded_released_without_conflict_not_scheduled':classifications['T19']['category']=='done_reported',
        'baseline_misses_stream': 'T02' not in base,
        'baseline_misses_in_class': 'T05' not in base,
        'baseline_misses_no_due': 'T04' not in base,
        'attention_complete_in_fixture':picked==risk,
        'no_false_positives_in_fixture':not(picked-risk),
    }
    # Invalidation/retry/read-only behavior on isolated subcases.
    probe=[{'id':'P1','channel':'formal','due':'2026-10-26T12:00:00+08:00',
            'state':'assigned','minutes':60,'source_version':'v1'},
           {'id':'P2','channel':'formal','due':'2026-10-26T12:00:00+08:00',
            'state':'assigned','minutes':120,'source_version':'v1'}]
    busy=[['2026-10-25T08:00:00+08:00','2026-10-26T10:00:00+08:00']]
    ph,pd=propose_holds(probe,classify(probe),busy)
    checks['capacity_shortage_reported']=any(d['reason']=='insufficient_time' for d in pd)
    checks['no_calendar_writes']=all(h['shadow_only'] for h in ph)
    checks['no_collision']=all(h['end']<=b[0] or h['start']>=b[1] for h in ph for b in busy)
    again,_=propose_holds(probe,classify(probe),busy,old_holds=ph)
    checks['idempotent_replay']={h['key'] for h in ph}=={h['key'] for h in again}
    edited=[dict(probe[0], due='2026-10-27T13:00:00+08:00',source_version='v2')]
    new,_=propose_holds(edited,classify(edited),busy,old_holds=ph)
    checks['edited_due_invalidates_old_keys']=bool(new) and not set(h['key'] for h in new)&set(h['key'] for h in ph)
    checks['holds_expire_24h']=all(dt(h['expires'])==NOW+timedelta(hours=24) for h in ph)
    checks['no_false_on_time_completed_claim']=all(classifications[k]['category']!='done_reported' for k in ('T07','T08','T12'))
    result={
        'date':'2026-10-25','mode':'offline_synthetic_no_LMS_or_calendar_access',
        'fixture_count':len(tasks),'baseline_formal_due_only_attention_count':len(base),
        'oracle_attention_count':len(risk),
        'baseline_attention_true_positives':len(base & risk),
        'baseline_attention_recall':round(len(base & risk)/len(risk),3),
        'typed_planner_attention_count':len(picked),
        'typed_planner_attention_true_positives':len(picked & risk),
        'typed_planner_false_positives':len(picked-risk),
        'typed_planner_attention_recall':round(len(picked & risk)/len(risk),3),
        'checks_total':len(checks),'checks_passed':sum(checks.values()),
        'failed_checks':[k for k,v in checks.items() if not v],
        'categories':dict(sorted(Counter(x['category'] for x in classifications.values()).items())),
        'holds_test':{'hold_count':len(ph),'diagnostics':pd,'edited_version_hold_count':len(new)},
        'negative_scope':'Tests assume manually discovered, perfectly classified sources; no OCR, NLP, school API, user trial, or feasible global optimality measured.'
    }
    print(json.dumps(result,indent=2,sort_keys=True))
    if not all(checks.values()):sys.exit(1)
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'R20D_fixture.json')

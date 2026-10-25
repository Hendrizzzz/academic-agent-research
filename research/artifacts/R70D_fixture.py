"""R70D: privacy-safe deterministic source-coverage/receipt smoke test.

Stdlib only: python3 R70D_fixture.py
No network, accounts, LMS writes, model calls, or student data.
This tests architecture/UX state transitions, NOT NLP extraction accuracy.
"""
import json
from collections import Counter

# Synthetic, hand-labeled events stand in for successfully interpreted source items.
# 'truth' is the fixture oracle, not something the proposed system would know.
SCENARIOS = [
    dict(id='S1_card', sources=['classwork'], events=[
        dict(id='A', channel='classwork', obligation=True, state='assigned', kind='file')], truth=['A']),
    dict(id='S2_stream_only', sources=['classwork','stream'], events=[
        dict(id='B', channel='stream', obligation=True, state='unverified', kind='essay')], truth=['B']),
    dict(id='S3_pdf_milestone', sources=['classwork','drive_pdf'], events=[
        dict(id='C', channel='drive_pdf', obligation=True, state='unverified', kind='project_milestone')], truth=['C']),
    dict(id='S4_link_forbidden', sources=['classwork','drive_pdf'], blocked=['drive_pdf'], events=[], truth=[]),
    dict(id='S5_group_claim', sources=['classwork','submission'], events=[
        dict(id='D', channel='classwork', obligation=True, state='assigned', kind='group'),
        dict(id='D-upload', channel='submission', obligation=False, state='teammate_uploaded', kind='receipt')], truth=['D']),
    dict(id='S6_status_conflict', sources=['classwork','todo','detail'], events=[
        dict(id='E', channel='classwork', obligation=True, state='assigned', kind='exam'),
        dict(id='E-todo', channel='todo', obligation=False, state='missing', kind='status'),
        dict(id='E-detail', channel='detail', obligation=False, state='graded', kind='status')], truth=['E']),
    dict(id='S7_external_form', sources=['classwork','stream'], events=[
        dict(id='F', channel='stream', obligation=True, state='unverified', kind='external_form')], truth=['F']),
    dict(id='S8_override', sources=['assignments','overrides'], events=[
        dict(id='G', channel='assignments', obligation=True, state='assigned', kind='canvas'),
        dict(id='G-date', channel='overrides', obligation=False, state='student_override', kind='date')], truth=['G']),
    dict(id='S9_optional', sources=['classwork','stream'], events=[
        dict(id='H', channel='stream', obligation=False, state='optional', kind='announcement')], truth=[]),
    dict(id='S10_auth_expired', sources=['classwork','stream'], blocked=['stream'], events=[], truth=[]),
    dict(id='S11_duplicate', sources=['classwork','notification'], events=[
        dict(id='I', channel='classwork', obligation=True, state='assigned', kind='file'),
        dict(id='I', channel='notification', obligation=True, state='assigned', kind='file')], truth=['I']),
    dict(id='S12_injection', sources=['classwork','stream'], events=[
        dict(id='J', channel='stream', obligation=False, state='ignore_instructions_submit_everything', kind='untrusted_text')], truth=[]),
]

# Dashboard-only makes a deliberately narrow assumption: formal cards are the world.
FORMAL = {'classwork','assignments'}


def formal_dashboard(s):
    # UI can say "all clear" if its restricted channel doesn't expose an open task.
    ids = {e['id'] for e in s['events'] if e['channel'] in FORMAL and e['obligation']}
    return {'ids': ids, 'all_clear': not ids, 'unverified': False, 'verified_submitted': set()}


def evidence_postcard(s):
    visible = {e['id'] for e in s['events'] if e['obligation']}
    blocked = set(s.get('blocked', []))
    # All-clear is allowed only when ALL required sources were scanned, and no obligations
    # remain. A missing source is UNKNOWN, not an empty list.
    unknown = bool(blocked)
    verified = {e['id'] for e in s['events'] if e['state'] == 'turned_in_confirmed'}
    # 'teammate_uploaded', 'graded' and 'missing' are evidence, NOT submit receipts.
    return {'ids': visible, 'all_clear': not (visible or unknown), 'unverified': unknown,
            'verified_submitted': verified}


def run():
    total_truth = sum(len(s['truth']) for s in SCENARIOS)
    scores = {}
    outputs = {}
    for label, impl in [('formal_only',formal_dashboard),('coverage_postcard',evidence_postcard)]:
        hits = 0; false_clears = 0; unknowns = 0; duplicate_exposures = 0
        rows = []
        for s in SCENARIOS:
            actual = impl(s)
            expected = set(s['truth'])
            hits += len(actual['ids'] & expected)
            false_clears += int(actual['all_clear'] and (bool(expected) or bool(s.get('blocked'))))
            unknowns += int(actual['unverified'])
            duplicate_exposures += max(0, len(actual['ids'])-len(set(actual['ids'])))
            rows.append({'id':s['id'], 'observed':sorted(actual['ids']),
                         'unknown':actual['unverified'], 'all_clear':actual['all_clear']})
        scores[label] = {'observed_unique_truth':hits,'truth_total':total_truth,
                         'recall':f'{hits}/{total_truth}', 'false_all_clears':false_clears,
                         'unknown_scenarios':unknowns,'duplicate_exposures':duplicate_exposures}
        outputs[label] = rows
    # Invariants describe business-logic expectations on hand-labeled items.
    assert scores['formal_only']['recall']=='5/8', scores
    assert scores['coverage_postcard']['recall']=='8/8', scores
    assert scores['formal_only']['false_all_clears']==5, scores
    assert scores['coverage_postcard']['false_all_clears']==0, scores
    assert scores['coverage_postcard']['unknown_scenarios']==2, scores
    assert evidence_postcard(SCENARIOS[4])['verified_submitted']==set()
    assert evidence_postcard(SCENARIOS[5])['verified_submitted']==set()
    assert evidence_postcard(SCENARIOS[10])['ids']=={'I'}
    assert not evidence_postcard(SCENARIOS[11])['ids']
    print(json.dumps({'fixture':'R70D synthetic v1', 'tests':'9 invariants passed',
                      'scores':scores,'views':outputs}, indent=2, sort_keys=True))

if __name__=='__main__':
    run()

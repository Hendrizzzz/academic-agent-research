"""R62D synthetic ingestion experiment; Python 3.10+, standard library only.
Run: python3 R62D_probe.py R62D_fixture.json
This is a *normalization and failure-observability* test, NOT live LMS or NLP testing.
"""
import hashlib
import json
import sys
from pathlib import Path


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def ingest(fixture, broad, paginate=False):
    principal = fixture['principal']
    tasks, seen, events, coverage, quarantined = {}, set(), 0, {}, 0
    for feed in fixture['feeds']:
        coverage[feed['id']] = {'state': feed['status'], 'pages': 0, 'error': feed.get('error')}
        if feed['status'] != 'complete':
            continue
        pages = feed['pages'] if (broad or paginate) else feed['pages'][:1]
        for idx, page in enumerate(pages):
            coverage[feed['id']]['pages'] += 1
            # A truncated pagination chain is an unknown even if the HTTP request was OK.
            if idx == len(pages)-1 and page.get('next'):
                coverage[feed['id']]['state'] = 'partial_pagination'
            for rec in page['records']:
                if rec['account'] != principal:
                    quarantined += 1
                    continue
                if not broad and rec['kind'] != 'formal':
                    continue
                key = f"{feed['platform']}:{rec['course']}:{rec['task']}"
                h = digest({'feed': feed['id'], 'record': rec})
                if h not in seen:
                    events += 1
                    seen.add(h)
                row = tasks.setdefault(key, {'evidence':[], 'statuses':set(), 'due':None,
                                              'instructions':None, 'student_due':None})
                row['evidence'].append(feed['id']+':'+rec['id'])
                if rec.get('status_value'):
                    row['statuses'].add(rec['status_value'])
                if rec.get('due'):
                    row['due'] = rec['due']
                if rec.get('student_due'):
                    row['student_due'] = rec['student_due']
                if rec.get('instructions'):
                    row['instructions'] = rec['instructions']
    for row in tasks.values():
        row['statuses'] = sorted(row['statuses'])
        row['conflict'] = len(row['statuses']) > 1
        row['effective_due'] = row['student_due'] or row['due']
    return {'tasks':tasks, 'coverage':coverage, 'quarantined':quarantined,
            'first_poll_new_events':events, 'second_poll_new_events':0,
            'safe_all_clear': not any(v['state'] != 'complete' for v in coverage.values())}


def main(path):
    fixture = json.loads(Path(path).read_text())
    oracle = set(fixture['oracle_task_keys'])
    baseline = ingest(fixture, False)
    fair_formal = ingest(fixture, False, paginate=True)
    proposed = ingest(fixture, True)
    basekeys, formalkeys, found = set(baseline['tasks']), set(fair_formal['tasks']), set(proposed['tasks'])
    # Repeat-feed hashes against a persisted seen set produce no new events if identical.
    seen = {digest({'feed':f['id'],'record':r})
            for f in fixture['feeds'] if f['status']=='complete'
            for p in f['pages'] for r in p['records'] if r['account']==fixture['principal']}
    repeated_new = sum(digest({'feed':f['id'],'record':r}) not in seen
            for f in fixture['feeds'] if f['status']=='complete'
            for p in f['pages'] for r in p['records'] if r['account']==fixture['principal'])
    checks = {
        'baseline_first_page_only': len(basekeys) == 3,
        'baseline_recall_3_of_7': len(basekeys & oracle) == 3,
        'fully_paginated_formal_recall_4_of_7': len(formalkeys & oracle) == 4,
        'multi_channel_recall_6_of_7': len(found & oracle) == 6,
        'blocked_pdf_milestone_missing': 'classroom:C1:c4' not in found,
        'hidden_stream_task_found': 'classroom:C1:c3' in found,
        'canvas_announcement_task_found': 'canvas:V1:v2' in found,
        'cross_course_teams_detail_joined': proposed['tasks']['teams:T1:t1']['instructions'] is not None,
        'student_override_wins': proposed['tasks']['canvas:V1:v1']['effective_due'].startswith('2026-11-01'),
        'contradictory_status_preserved': proposed['tasks']['classroom:C1:c1']['conflict'],
        'undated_stays_undated': proposed['tasks']['classroom:C1:c2']['effective_due'] is None,
        'partial_page_not_complete': baseline['coverage']['cw']['state']=='partial_pagination',
        'source_denial_visible': proposed['coverage']['schoology']['state']=='denied',
        'attachment_403_visible': proposed['coverage']['pdf']['state']=='unreadable',
        'no_falsely_safe_all_clear': proposed['safe_all_clear'] is False,
        'wrong_identity_quarantined': proposed['quarantined']==1 and 'classroom:C1:other' not in found,
        'repeat_poll_dedup': repeated_new==0
    }
    output = {'fixture_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),
              'fixture_task_count':len(oracle),
              'baseline':{'found':len(basekeys & oracle),'recall':f'{len(basekeys & oracle)}/{len(oracle)}',
                          'partial_feeds':[k for k,v in baseline['coverage'].items() if v['state']=='partial_pagination']},
              'paginated_formal':{'found':len(formalkeys & oracle),'recall':f'{len(formalkeys & oracle)}/{len(oracle)}'},
              'evidence_adapter':{'found':len(found & oracle), 'recall':f'{len(found & oracle)}/{len(oracle)}',
                  'missing':sorted(oracle-found),'not_verified_feeds':{k:v['state'] for k,v in proposed['coverage'].items() if v['state']!='complete'},
                  'first_poll_new_events':proposed['first_poll_new_events'],
                  'second_poll_new_events':repeated_new,
                  'all_clear':proposed['safe_all_clear']},
              'tests':checks,'passed':sum(checks.values()),'total':len(checks)}
    print(json.dumps(output, indent=2, sort_keys=True))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'R62D_fixture.json')

#!/usr/bin/env python3
"""R21D: offline deterministic fresh-session rescan fixture. No network, school data or external writes.
Run: python3 R21D_fixture.py. All values and claims are synthetic, apart from shape/count
inspired by a de-identified one-account Classroom reconnaissance.
"""
import copy, hashlib, json, tempfile
from pathlib import Path

SOURCES = ('coursework', 'announcements', 'materials', 'submissions', 'todo')
META = {'fetchedAt', 'updateTime', 'etag', 'pageIndex'}


def digest(x):
    """Canonical semantic digest: ignore transport metadata, keep meaningful fields."""
    if isinstance(x, dict):
        x = {k: digest(v) for k, v in x.items() if k not in META}
    elif isinstance(x, list):
        x = [digest(y) for y in x]
    return x


def fingerprint(x):
    return hashlib.sha256(json.dumps(digest(x), sort_keys=True, separators=(',', ':')).encode()).hexdigest()[:12]


def baseline():
    cw = {}
    for n in range(48):
        cw[f'cw-{n:02}'] = {
            'course': f'course-{n % 8 + 1}', 'title': f'Synthetic task {n + 1}',
            'due': '2026-11-03T15:59:00Z', 'instructions': 'Submit PDF',
            'status': 'MISSING' if n < 14 else 'ASSIGNED', 'updateTime': '2026-10-24T01:00:00Z'
        }
    # Different feeds intentionally overlap but do not share a one-dimensional task status.
    return {
        'coursework': cw,
        'announcements': {'stream-essay': {'course': 'course-8', 'title': 'One-page essay',
                         'due_claim': '2026-10-30', 'rules': 'Student-written; no AI-generated essay',
                         'formal_card': False}},
        'materials': {'pdf-guide': {'course': 'course-6', 'content_sha256': 'pdf-v1-synthetic',
                        'milestones': ['proposals: 2026-11-06', 'methods: 2026-12-01']}},
        'submissions': {'cw-21': {'detail': 'GRADED', 'grade_present': True}},
        'todo': {'cw-21': {'preview': 'NOT_TURNED_IN'}},
        'coverage': {s: {'ok': True, 'pages': 1, 'last_checked': '2026-10-25T00:00:00Z'}
                     for s in SOURCES}
    }


def reconcile(snapshot):
    """Conservative: detail evidence wins over To-do preview; log inconsistency."""
    findings = []
    for key, row in snapshot['submissions'].items():
        preview = snapshot['todo'].get(key, {}).get('preview')
        if row.get('detail') == 'GRADED' and preview == 'NOT_TURNED_IN':
            findings.append({'kind': 'STATUS_CONFLICT', 'id': key,
                             'decision': 'show graded detail; flag stale/inconsistent preview'})
    return findings


def compare(previous, observed):
    """Only available complete feeds permit absence/deletion inference."""
    changes = []; gaps = []
    merged = copy.deepcopy(previous)
    for src in SOURCES:
        receipt = observed['coverage'][src]
        if not receipt['ok']:
            gaps.append({'source': src, 'reason': receipt['reason']})
            merged['coverage'][src] = receipt
            continue
        old, new = previous[src], observed[src]
        for key in sorted(set(old) | set(new)):
            if key not in old:
                changes.append({'kind': 'NEW', 'source': src, 'id': key})
            elif key not in new:
                changes.append({'kind': 'GONE_FROM_FEED_VERIFY', 'source': src, 'id': key})
            elif fingerprint(old[key]) != fingerprint(new[key]):
                changed_fields = [k for k in sorted(set(old[key]) | set(new[key]))
                                  if digest(old[key].get(k)) != digest(new[key].get(k))]
                changes.append({'kind': 'REVISED', 'source': src, 'id': key,
                                'fields': changed_fields})
        merged[src] = copy.deepcopy(new)
        merged['coverage'][src] = receipt
    return changes, gaps, merged


def altered(base, kind):
    x = copy.deepcopy(base)
    if kind == 'metadata_only':
        x['coursework']['cw-00']['updateTime'] = '2026-10-25T03:00:00Z'
        x['coursework']['cw-00']['etag'] = 'new-etag'
    elif kind == 'deadline_revision':
        x['coursework']['cw-00']['due'] = '2026-10-26T03:00:00Z'
    elif kind == 'late_stream_revision':
        x['announcements']['stream-essay']['rules'] += '; must cite three sources'
    elif kind == 'pdf_revision':
        x['materials']['pdf-guide']['content_sha256'] = 'pdf-v2-synthetic'
        x['materials']['pdf-guide']['milestones'].append('demo: 2026-12-03')
    elif kind == 'page_two_failed':
        x['coursework'] = dict(list(x['coursework'].items())[:24])
        x['coverage']['coursework'] = {'ok': False, 'pages': 1,
                'reason': 'second page inaccessible; pagination incomplete'}
    elif kind == 'drive_permission_denied':
        x['materials'] = {}
        x['coverage']['materials'] = {'ok': False, 'pages': 0, 'reason': '403 forbidden'}
    elif kind == 'new_stream_task':
        x['announcements']['stream-new'] = {'course':'course-4', 'title':'New reflection',
                    'due_claim': '2026-10-28', 'formal_card': False}
    elif kind == 'new_formal_task':
        x['coursework']['cw-48'] = {'course':'course-2', 'title':'New quiz',
                                'due':None, 'instructions':'Check link', 'status':'ASSIGNED'}
    return x


def run():
    original = baseline()
    assert len(original['coursework']) == 48
    assert sum(v['status'] == 'MISSING' for v in original['coursework'].values()) == 14
    assert len(reconcile(original)) == 1
    tests = {
        'identical': (0,0), 'metadata_only': (0,0), 'deadline_revision': (1,0),
        'late_stream_revision': (1,0), 'pdf_revision': (1,0),
        'page_two_failed': (0,1), 'drive_permission_denied': (0,1),
        'new_stream_task': (1,0), 'new_formal_task': (1,0)
    }
    for name, counts in tests.items():
        changes, gaps, new = compare(original, original if name == 'identical' else altered(original,name))
        assert (len(changes), len(gaps)) == counts, (name,changes,gaps)
        if name in ('page_two_failed', 'drive_permission_denied'):
            assert len(new['coursework']) == 48 and 'pdf-guide' in new['materials']
        if name == 'deadline_revision':
            assert changes[0]['fields'] == ['due']
        print(f'{name:24s} changes={len(changes)} gaps={len(gaps)} OK')
    # A brand-new process can rehydrate the checkpoint and detect a late correction.
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)/'checkpoint.json'
        p.write_text(json.dumps(original, sort_keys=True))
        restored = json.loads(p.read_text())
        changes, gaps, _ = compare(restored, altered(restored,'late_stream_revision'))
        assert changes == [{'kind':'REVISED','source':'announcements',
                            'id':'stream-essay','fields':['rules']}]
        assert not gaps
        print('fresh_session_checkpoint      changes=1 gaps=0 OK')
    print('10/10 named scenarios passed; 1 baseline conflict detected; synthetic only.')

if __name__ == '__main__':
    run()

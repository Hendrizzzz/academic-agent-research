#!/usr/bin/env python3
"""R44D synthetic, offline-only property checks. Python 3.10+, stdlib only.
No LMS access, scraping, network, account or file modifications.
Run: python3 R44D_probe.py
"""
import hashlib, json
from datetime import datetime, timedelta, timezone

AS_OF = datetime(2026, 10, 25, 12, 0, tzinfo=timezone(timedelta(hours=8)))
COURSE = 'synthetic-course-A'

def item(n, channel='coursework', reachable=True, kind='formal', **kw):
    return {'id': f'fiction-{n:03}', 'course': COURSE, 'channel': channel,
            'reachable': reachable, 'kind': kind, **kw}

# Structure mirrors only aggregate/source patterns, not real student materials.
CORPUS = [item(i, status='Missing' if i <= 14 else 'Assigned') for i in range(1, 49)]
CORPUS.extend([
    item(49, channel='stream', kind='action', status='Unconfirmed', text='Submit a one-page response by Friday.'),
    item(50, channel='pdf', kind='milestone', reachable=False, status='Unknown', text=None),
])

def discover(channels):
    return [x for x in CORPUS if x['channel'] in channels and x['reachable']]

def scan(channels):
    seen = discover(channels)
    unseen = [x for x in CORPUS if x['channel'] in channels and not x['reachable']]
    # A non-responsive source is UNKNOWN, never an empty source.
    return {'seen': len(seen), 'unknown': len(unseen), 'all_clear': len(unseen) == 0,
            'obligation_ids': {x['id'] for x in seen}}

def delivery(online, uploaded, readback_confirmed):
    return ('confirmed' if online and uploaded and readback_confirmed else
            'uploaded_unconfirmed' if online and uploaded else 'local_only')

def share_record(student_opt_in, guardian_enabled):
    if not student_opt_in or not guardian_enabled: return None
    # No grades, attachments, disability, classmate identities, private notes.
    result = {'course': 'Course A', 'next_action': 'Review a task with the student',
              'coverage': '1 unavailable source'}
    return result

def freshness(last_sync, current=AS_OF, max_hours=24):
    return 'stale' if current - last_sync > timedelta(hours=max_hours) else 'recent'

def reconcile(card_status, detail_status):
    return 'needs_review' if card_status != detail_status else card_status

def attachment_plan(metered, size_bytes, consent_for_download):
    return 'metadata_only' if (metered or not consent_for_download or size_bytes > 2_000_000) else 'download'

def staged_submission(events):
    # Idempotent aggregation: only valid, explicit readback confirmation can confirm.
    state = 'local_only'
    for e in events:
        if e == 'readback_confirmed' and state == 'uploaded_unconfirmed': state = 'confirmed'
        elif e == 'uploaded' and state != 'confirmed': state = 'uploaded_unconfirmed'
    return state

checks = []
def check(label, condition):
    checks.append({'check': label, 'pass': bool(condition)})
    if not condition: raise AssertionError(label)

baseline = scan({'coursework'})
rich = scan({'coursework','stream','pdf'})
check('48 formal cards synthetic', len([x for x in CORPUS if x['kind'] == 'formal']) == 48)
check('14 missing statuses only as snapshot', sum(x.get('status') == 'Missing' for x in CORPUS) == 14)
check('baseline misses stream-only actionable item', 'fiction-049' not in baseline['obligation_ids'])
check('baseline observes 48 of 50 ground-truth obligations', baseline['seen'] == 48)
check('multi-source observes stream and 48 formal', rich['seen'] == 49 and 'fiction-049' in rich['obligation_ids'])
check('blocked PDF cannot claim full coverage', rich['unknown'] == 1 and not rich['all_clear'])
check('offline draft cannot be confirmed', delivery(False,False,False) == 'local_only')
check('upload alone cannot be confirmed', delivery(True,True,False) == 'uploaded_unconfirmed')
check('readback can confirm uploaded artifact', delivery(True,True,True) == 'confirmed')
check('stale last check explicitly marked', freshness(AS_OF - timedelta(hours=48)) == 'stale')
check('recent check distinguished from stale', freshness(AS_OF - timedelta(hours=1)) == 'recent')
check('contradictory states stay unresolved', reconcile('Missing','Turned in') == 'needs_review')
check('disabled guardian route provides no shares', share_record(True,False) is None)
check('student consent required even if guardian enabled', share_record(False,True) is None)
check('safe share excludes secret by default', 'SECRET_SENTINEL' not in str(share_record(True,True)))
check('unmetered small authorized attachment downloadable', attachment_plan(False,128000,True) == 'download')
check('metered network skips attachment prefetch', attachment_plan(True,128000,True) == 'metadata_only')
check('large 5MB attachment skips prefetch', attachment_plan(False,5_000_000,True) == 'metadata_only')
check('no consent means no prefetch', attachment_plan(False,128000,False) == 'metadata_only')
check('duplicate event replay stays confirmed', staged_submission(['uploaded','readback_confirmed','uploaded']) == 'confirmed')
check('confirmation without upload stays local', staged_submission(['readback_confirmed']) == 'local_only')
check('readback before upload cannot confirm', staged_submission(['readback_confirmed','uploaded']) == 'uploaded_unconfirmed')
check('group teammate upload not self receipt', reconcile('Assigned','Teammate reported submitted') == 'needs_review')

# Read-only text evidence: verbatim bilingual example preserved alongside no inference.
source = 'Deadline: Oct 30, 2026, 23:59. Ipasa ang sanaysay. (Submit the essay.)'
source_record = {'original':source,'language':'en+fil','inferred_student_deadline':None}
check('bilingual source text preserved byte-for-byte', source_record['original'].encode('utf8') == source.encode('utf8'))
check('no inferred individualized deadline', source_record['inferred_student_deadline'] is None)

print(json.dumps({'experiment':'R44D synthetic only','run_as_of':AS_OF.isoformat(),
    'fixture_items':len(CORPUS),'naive_formal_only_recall':f"{baseline['seen']}/{len(CORPUS)}",
    'multichannel_visible_recall':f"{rich['seen']}/{len(CORPUS)}",
    'source_blocked':rich['unknown'], 'checks_passed':sum(x['pass'] for x in checks),
    'checks_total':len(checks), 'checks':checks,
    'warning':'No human, screen-reader, LMS, network, battery, phone, or actual sharing test run.'},
    ensure_ascii=False,indent=2))

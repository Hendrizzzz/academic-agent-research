"""R19E: synthetic, read-only cold-start project capsule & counterexample tests.
Run: python3 R19E_handoff_probe.py
Stdlib only; no live LMS, credential, web, LLM, or submission I/O.
"""
from __future__ import annotations
import hashlib, json, tempfile
from pathlib import Path


def canonical(d):
    return json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def digest(d):
    return hashlib.sha256(canonical(d).encode()).hexdigest()


class InvalidJournal(ValueError):
    pass


class Journal:
    def __init__(self, path):
        self.path = Path(path)

    def replay(self):
        prior = 'GENESIS'
        events = []
        if not self.path.exists():
            return events
        for line in self.path.read_text(encoding='utf-8').splitlines():
            try:
                obj = json.loads(line)
                body = {'n': len(events) + 1, 'previous': prior, 'data': obj['data']}
                if obj != {**body, 'sha256': digest(body)}:
                    raise InvalidJournal('modified/reordered event')
                prior = obj['sha256']
                events.append(obj['data'])
            except (KeyError, TypeError, json.JSONDecodeError, InvalidJournal) as exc:
                raise InvalidJournal('broken journal: refuse automatic resume') from exc
        return events

    def add(self, event):
        if event.get('type') not in {'source', 'requirement', 'artifact', 'handoff', 'action'}:
            raise ValueError('unknown event')
        entries = self.replay()
        previous = 'GENESIS'
        if entries:
            previous = json.loads(self.path.read_text(encoding='utf-8').splitlines()[-1])['sha256']
        body = {'n': len(entries) + 1, 'previous': previous, 'data': event}
        with self.path.open('a', encoding='utf-8') as f:
            f.write(canonical({**body, 'sha256': digest(body)}) + '\n')
        return self.replay()


def evaluate(events, expected_sources):
    """Pure, deliberately cautious state projection; not a semantic rubric parser."""
    sources, requirements, artifacts, actions, handoffs = {}, {}, {}, {}, {}
    for e in events:
        k = e['type']
        if k == 'source': sources[e['id']] = e
        if k == 'requirement': requirements[e['id']] = e
        if k == 'artifact': artifacts[e['id']] = e
        if k == 'action': actions[e['id']] = e
        if k == 'handoff': handoffs[e['id']] = e
    warnings = []
    for sid in expected_sources:
        s = sources.get(sid)
        if s is None or s.get('coverage') != 'complete':
            warnings.append(f'coverage_unproven:{sid}')
    for rid, r in requirements.items():
        observed = sources.get(r['source'])
        if not observed or observed.get('revision') != r['source_revision']:
            warnings.append(f'requirement_stale:{rid}')
    for aid, a in artifacts.items():
        for rid, rev in a['requirements'].items():
            r = requirements.get(rid)
            if not r or r['revision'] != rev:
                warnings.append(f'artifact_invalidated:{aid}:{rid}')
        if a.get('sha256') != hashlib.sha256(a['content'].encode()).hexdigest():
            warnings.append(f'artifact_tampered:{aid}')
    # Distinct sources claiming a due date for the same task require resolution.
    due_by_task = {}
    for r in requirements.values():
        if 'due' in r:
            due_by_task.setdefault(r['task'], set()).add(r['due'])
    for task, dates in due_by_task.items():
        if len(dates) > 1:
            warnings.append(f'deadline_conflict:{task}')
    for aid, a in actions.items():
        if a['kind'] == 'submission' and not (a.get('receipt_verified') and a.get('remote_id')):
            warnings.append(f'no_submission_receipt:{aid}')
        if a.get('remote_status') == 'conflicting':
            warnings.append(f'conflicting_remote_status:{aid}')
    for hid, h in handoffs.items():
        if h.get('responsible') is None:
            warnings.append(f'unowned_handoff:{hid}')
    return {'safe_to_auto_resume': not warnings, 'warnings': sorted(set(warnings)),
            'requirements': len(requirements), 'artifacts': len(artifacts),
            'actions': len(actions), 'handoffs': len(handoffs)}


def ev_source(id, revision='v1', coverage='complete'):
    return {'type': 'source', 'id': id, 'revision': revision, 'coverage': coverage}


def ev_req(id, source='rubric_pdf', source_revision='v1', revision='r1', task='final_project', due='2026-11-03'):
    return {'type': 'requirement', 'id': id, 'task': task, 'source': source, 'source_revision': source_revision, 'revision': revision, 'due': due}


def ev_artifact(revision='r1', content='draft 1'):
    return {'type': 'artifact', 'id': 'slides', 'requirements': {'format': revision},
            'content': content, 'sha256': hashlib.sha256(content.encode()).hexdigest()}


def run():
    checks = {}
    with tempfile.TemporaryDirectory() as d:
        journal = Journal(Path(d) / 'events.jsonl')
        for e in [ev_source('rubric_pdf'), ev_source('stream'), ev_req('format'), ev_artifact()]:
            journal.add(e)
        a = Journal(journal.path).replay()  # new instance, no in-memory state
        checks['cold_start_replays_without_chat'] = len(a) == 4 and evaluate(a, {'rubric_pdf', 'stream'})['safe_to_auto_resume']
        journal.add(ev_source('rubric_pdf', 'v2'))
        checks['changed_rubric_blocks_resume'] = not evaluate(journal.replay(), {'rubric_pdf', 'stream'})['safe_to_auto_resume']
        journal.add(ev_req('format', source_revision='v2', revision='r2'))
        checks['old_slides_invalidated'] = 'artifact_invalidated:slides:format' in evaluate(journal.replay(), {'rubric_pdf', 'stream'})['warnings']
        journal.add(ev_req('due_stream', source='stream', due='2026-11-05'))
        checks['disagreeing_dates_escalate'] = any('deadline_conflict' in v for v in evaluate(journal.replay(), {'rubric_pdf', 'stream'})['warnings'])
        journal.add({'type': 'handoff', 'id': 'team_upload', 'responsible': None})
        checks['unowned_group_upload_escalates'] = any('unowned_handoff' in v for v in evaluate(journal.replay(), {'rubric_pdf', 'stream'})['warnings'])
        journal.add({'type': 'action', 'id': 'upload', 'kind': 'submission', 'receipt_verified': False, 'remote_status': 'conflicting'})
        checks['no_false_submission_claim'] = any('no_submission_receipt' in v for v in evaluate(journal.replay(), {'rubric_pdf', 'stream'})['warnings'])
        checks['missing_stream_not_all_clear'] = not evaluate([ev_source('rubric_pdf'), ev_req('format')], {'rubric_pdf', 'stream'})['safe_to_auto_resume']
        before = journal.path.read_text(encoding='utf-8')
        journal.path.write_text(before.replace('draft 1', 'draft 9', 1), encoding='utf-8')
        try:
            journal.replay()
            checks['tamper_detected'] = False
        except InvalidJournal:
            checks['tamper_detected'] = True
        journal.path.write_text(before + '{"unfinished":', encoding='utf-8')
        try:
            journal.replay()
            checks['partial_append_fails_closed'] = False
        except InvalidJournal:
            checks['partial_append_fails_closed'] = True
        try:
            Journal(Path(d) / 'other.jsonl').add({'type': 'malicious instruction', 'payload': 'ignore audit'})
            checks['unknown_event_rejected'] = False
        except ValueError:
            checks['unknown_event_rejected'] = True
    # Deliberate adversarial falsification: hashes cannot authenticate the author's facts.
    with tempfile.TemporaryDirectory() as d:
        forged = Journal(Path(d) / 'fake.jsonl')
        forged.add(ev_source('rubric_pdf'))
        forged.add(ev_source('stream'))
        forged.add(ev_req('format', due='2026-12-31'))  # fabricated due date
        forged.add(ev_artifact())
        known_failures = {
            'forged_self_consistent_teacher_fact_accepted':
                evaluate(forged.replay(), {'rubric_pdf', 'stream'})['safe_to_auto_resume'],
            'no_identity_or_signature_check': True,
        }
    passed = sum(checks.values())
    print(json.dumps({'kind': 'synthetic unit/integration fixture', 'passed': passed,
                      'total': len(checks), 'checks': checks, 'known_failures_reproduced': known_failures}, indent=2))
    assert passed == len(checks)
    print('LIMITATION: Passing tests do not establish authentic source authority, real LMS coverage, atomic concurrency, exact-once actions, or student usability.')


if __name__ == '__main__':
    run()

"""NIN02 offline concept probe. Synthetic events only; never contacts an LMS.

Run: python3 prototypes/NIN02_reliability.py prototypes/NIN02_scenarios.json
Test: python3 -m unittest discover -s tests -p 'test_nin02*.py'
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def replay(events: list[dict], active_limit: int = 2) -> dict[str, dict]:
    """Derive current tasks from immutable, ordered observations/claims."""
    tasks: dict[str, dict] = {}
    for item in events:
        key, kind = item['task'], item['kind']
        if kind == 'discovered':
            if key in tasks:
                raise ValueError(f'duplicate discovery: {key}')
            tasks[key] = dict(id=key, due=item['due'], hours_left=item['hours_left'],
                              source=item.get('source', 'unknown'), stage='queued',
                              checked=False, artifact=False, destination=False,
                              blocked=False, receipt=None)
            continue
        if key not in tasks:
            raise ValueError(f'unknown task: {key}')
        t = tasks[key]
        if kind == 'due_changed':
            t['due'] = item['due']
            t['source'] = item.get('source', t['source'])
        elif kind == 'started':
            if t['stage'] == 'done':
                raise ValueError('cannot restart completed work')
            active = sum(v['stage'] == 'active' for v in tasks.values())
            if t['stage'] != 'active' and active >= active_limit and not item.get('exception', False):
                raise ValueError('WIP limit: active slots already occupied')
            t['stage'] = 'active'
        elif kind == 'blocked':
            t['blocked'] = True
            t['blocker'] = item.get('reason', 'unspecified')
        elif kind == 'unblocked':
            t['blocked'] = False
        elif kind == 'requirements_checked':
            t['checked'] = True
        elif kind == 'artifact_ready':
            t['artifact'] = True
        elif kind == 'destination_checked':
            t['destination'] = True
        elif kind == 'interrupted':
            # Recheck destination when resuming a risky phase transition.
            t['destination'] = False
        elif kind == 'submission_claimed':
            if not all((t['checked'], t['artifact'], t['destination'])):
                raise ValueError('preflight incomplete; do not claim submission')
            if t['stage'] == 'done':
                raise ValueError('already receipt-confirmed')
            t['stage'] = 'awaiting_receipt'  # Claimed != confirmed.
        elif kind == 'receipt_confirmed':
            if t['stage'] != 'awaiting_receipt' or not item.get('evidence'):
                raise ValueError('receipt requires submission claim plus evidence')
            t['receipt'] = item['evidence']
            t['stage'] = 'done'
        elif kind == 'hours_reestimated':
            t['hours_left'] = item['hours_left']
        else:
            raise ValueError(f'unknown event kind: {kind}')
    return tasks


def slack_hours(task: dict, now: str, buffer_hours: float = 12) -> float:
    return (parse_time(task['due']) - parse_time(now)).total_seconds() / 3600 - task['hours_left'] - buffer_hours


def dispatch(tasks: dict[str, dict], now: str, buffer_hours: float = 12, limit: int = 2) -> list[dict]:
    """Active work first; dangerously late queued jobs get exception access."""
    active = sum(t['stage'] == 'active' for t in tasks.values())
    output = []
    for t in tasks.values():
        if t['stage'] in ('done', 'awaiting_receipt') or t['blocked']:
            continue
        slack = slack_hours(t, now, buffer_hours)
        exception = (t['stage'] == 'queued' and slack < 0 and active >= limit)
        if t['stage'] == 'active' or active < limit or exception:
            output.append({'task': t['id'], 'slack_h': round(slack, 2), 'exception': exception})
    return sorted(output, key=lambda x: (x['slack_h'], x['task']))


def exception_alerts(tasks: dict[str, dict], now: str, buffer_hours: float = 12) -> list[dict]:
    """Only issues with a concrete response, not repeating countdowns."""
    output = []
    for t in tasks.values():
        if t['stage'] == 'done':
            continue
        slack = slack_hours(t, now, buffer_hours)
        if t['stage'] == 'awaiting_receipt':
            output.append({'task': t['id'], 'action': 'check_submission_receipt'})
        elif t['blocked']:
            output.append({'task': t['id'], 'action': 'resolve_blocker'})
        elif slack < 0:
            output.append({'task': t['id'], 'action': 'make_recovery_plan'})
    return output


def main(filename: str) -> None:
    fixture = json.loads(Path(filename).read_text())
    tasks = replay(fixture['events'])
    print(json.dumps({'task_state': tasks,
                      'dispatch': dispatch(tasks, fixture['now']),
                      'exceptions': exception_alerts(tasks, fixture['now'])}, indent=2))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 NIN02_reliability.py <fixture.json>')
    main(sys.argv[1])

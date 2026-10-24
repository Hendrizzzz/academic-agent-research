"""R20A synthetic shadow-planning probe. stdlib only; no LMS/auth/calendar writes.
Run: python R20A_shadow_planner_probe.py
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

TZ = '+08:00'
def dt(value):
    return datetime.fromisoformat(value)

@dataclass(frozen=True)
class Work:
    key: str
    kind: str = 'deliverable'        # deliverable | attendance | participation
    due: str | None = None          # independently verified effective hard due
    close: str | None = None        # submission lock, distinct from due
    meeting: str | None = None      # live participation time, not a due time
    mentioned_due: str | None = None  # date in prose, pending verification
    minutes: int = 30
    requires: tuple[str, ...] = () # human-verified prerequisites
    status: str = 'open'            # open | submitted | missing_closed
    conflict: bool = False
    stale: bool = False
    route: str = 'online'           # online | in_person | team | external

@dataclass(frozen=True)
class Slot:
    start: str
    end: str


def triage(work, completed=frozenset()):
    if work.status == 'submitted':
        return 'receipt-only'
    if work.status == 'missing_closed':
        return 'teacher-follow-up-not-autosubmit'
    if work.conflict:
        return 'verify-conflicting-date'
    if work.stale:
        return 'refresh-before-scheduling'
    if any(x not in completed for x in work.requires):
        return 'blocked-by-prerequisite'
    if work.route == 'team':
        return 'confirm-team-ownership'
    if work.route == 'external':
        return 'verify-external-submission-path'
    if work.kind in {'attendance','participation'}:
        return 'prep-for-in-person' if work.meeting else 'verify-session-time'
    if work.due:
        return 'plan-before-hard-due'
    if work.mentioned_due:
        return 'verify-prose-only-date'
    return 'undated-review-queue'


def shadow_plan(works, slots, completed=frozenset()):
    """Conservative first-fit allocation. Returns suggestions, not calendar events.
    Never conflates close time with the on-time due, never invents date from prose.
    Slots must be pre-cleared manually; no overlap. Scheduling is non-preemptive.
    """
    slots = sorted([(dt(s.start), dt(s.end)) for s in slots])
    assert all(a < b for a,b in slots)
    assert all(slots[i][1] <= slots[i+1][0] for i in range(len(slots)-1))
    states = {w.key: triage(w,completed) for w in works}
    eligible = [w for w in works if states[w.key] in {'plan-before-hard-due','prep-for-in-person'}]
    eligible.sort(key=lambda w: dt(w.meeting or w.due))
    holds = []
    for w in eligible:
        latest = dt(w.meeting or w.due)
        needed = timedelta(minutes=w.minutes)
        placed = False
        for i,(start,end) in enumerate(slots):
            finish = start + needed
            if finish <= end and finish <= latest:
                holds.append((w.key, start.isoformat(), finish.isoformat(), 'DRAFT_NOT_RESERVED'))
                slots[i] = (finish,end)
                placed = True
                break
        if not placed:
            states[w.key] = 'no-feasible-short-window'
    return states, holds


def test():
    now = '2026-10-25T08:00:00+08:00' # fixture only; not actual session time
    slots=[Slot('2026-10-25T08:00:00+08:00','2026-10-25T09:00:00+08:00'),
           Slot('2026-10-26T08:00:00+08:00','2026-10-26T09:00:00+08:00')]
    works=[
        Work('ordinary',due='2026-10-26T23:59:00+08:00',close='2026-10-28T23:59:00+08:00',minutes=30),
        Work('in_class',kind='attendance',meeting='2026-10-25T08:30:00+08:00',minutes=20,route='in_person'),
        Work('undated'),
        Work('stream_prose',mentioned_due='2026-10-30T00:00:00+08:00'),
        Work('conflict',due='2026-10-27T08:00:00+08:00',conflict=True),
        Work('closed',due='2026-10-24T08:00:00+08:00',status='missing_closed'),
        Work('submitted',due='2026-10-26T08:00:00+08:00',status='submitted'),
        Work('blocked',due='2026-10-30T08:00:00+08:00',requires=('approval',)),
        Work('team',due='2026-10-27T08:00:00+08:00',route='team'),
        Work('external',due='2026-10-27T08:00:00+08:00',route='external'),
        Work('stale',due='2026-10-27T08:00:00+08:00',stale=True),
        Work('too_long',due='2026-10-25T08:20:00+08:00',minutes=45),
    ]
    states,holds=shadow_plan(works,slots)
    by_key={k:(dt(s),dt(e),r) for k,s,e,r in holds}
    checks={
        'cutoff-is-not-deadline': by_key['ordinary'][1] <= dt('2026-10-26T23:59:00+08:00'),
        'meeting-is-not-submission':states['in_class']=='prep-for-in-person' and by_key['in_class'][1] <= dt('2026-10-25T08:30:00+08:00'),
        'undated-not-ignored':states['undated']=='undated-review-queue',
        'prose-date-not-promoted':states['stream_prose']=='verify-prose-only-date',
        'conflicting-date-not-promoted':states['conflict']=='verify-conflicting-date',
        'closed-not-autosubmitted':states['closed']=='teacher-follow-up-not-autosubmit',
        'submitted-has-receipt-state':states['submitted']=='receipt-only',
        'prerequisite-blocks':states['blocked']=='blocked-by-prerequisite',
        'team-ownership-not-inferred':states['team']=='confirm-team-ownership',
        'external-receipt-not-inferred':states['external']=='verify-external-submission-path',
        'stale-not-treated-current':states['stale']=='refresh-before-scheduling',
        'infeasible-short-window-detected':states['too_long']=='no-feasible-short-window',
        'slots-do-not-overlap':all(by_key[a][1] <= by_key[b][0] or by_key[b][1] <= by_key[a][0] for a in by_key for b in by_key if a!=b),
        'no-calendar-writes':all(t[3]=='DRAFT_NOT_RESERVED' for t in holds),
        'timezones-preserved':all(by_key[k][0].utcoffset()==timedelta(hours=8) for k in by_key),
    }
    for k,v in checks.items():
        print(('PASS' if v else 'FAIL'),k)
    print('hold_count',len(holds),'triage_count',len(states),'pass_count',sum(checks.values()))
    assert all(checks.values())

if __name__=='__main__':
    test()

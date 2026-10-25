#!/usr/bin/env python3
"""R43D offline, anonymized cross-LMS source-coverage contract probe.
No remote requests, credentials, grade records, or LMS writes. Python 3.9+.
This tests a decision rule against constructed cases, NOT real connector recall.
"""
import json
from collections import Counter

# id, LMS, scenario, feed-visible, independently readable sources, sources checked,
# expectation known from synthetic fixture, local source/receipt metadata
FIXTURE = [
    ("C1","Canvas","dated assignment",True,["assignments"],["planner","assignments"],"task"),
    ("C2","Canvas","module page without assignment",False,["modules"],["planner","modules"],"task"),
    ("C3","Canvas","undated announcement requirement",False,["announcements"],["planner","announcements"],"task"),
    ("M1","Moodle","dated assignment",True,["assignment"],["timeline","assignment"],"task"),
    ("M2","Moodle","sixth activity hidden by dashboard truncation",False,["course"],["timeline","course"],"task"),
    ("M3","Moodle","restricted lesson, cannot yet inspect",False,[],["timeline"],"blocked"),
    ("T1","Teams","published assignment",True,["assignments"],["assignments"],"task"),
    ("T2","Teams","channel post gives extra deadline",False,["channel"],["assignments","channel"],"task"),
    ("T3","Teams","school consent denies Graph; browser not inspected",False,[],["assignments"],"blocked"),
    ("B1","Blackboard","graded assignment",True,["content"],["activity","content"],"task"),
    ("B2","Blackboard","dismissed activity item still in content",False,["content"],["activity","content"],"task"),
    ("B3","Blackboard","ungraded discussion prompt",False,["discussion"],["activity","discussion"],"task"),
    ("S1","Schoology","submittable assignment",True,["materials"],["overdue","materials"],"task"),
    ("S2","Schoology","external LTI completion not reflected in overdue",False,["materials"],["overdue","materials"],"task"),
    ("S3","Schoology","Teams linked; integration sync ERROR",False,["linked_teams"],["overdue","linked_teams"],"task"),
]

def classify(row):
    ident, lms, scenario, feed, readable, checked, ground_truth = row
    if not readable:
        return "needs_source_access"
    if scenario.endswith("integration sync ERROR"):
        return "needs_reconciliation"
    return "discovered_needs_receipt"

def completion(previous_present, current_present, authoritative_receipt):
    # The absence of an ICS event is never submission proof.
    if authoritative_receipt:
        return "verified_done"
    if previous_present and not current_present:
        return "missing_source_not_done"
    return "open"

def main():
    assert len(FIXTURE) == 15 and len({x[0] for x in FIXTURE}) == 15
    assert len({x[1] for x in FIXTURE}) == 5
    assert all(x[6] == "task" or not x[4] for x in FIXTURE)
    statuses = Counter(classify(x) for x in FIXTURE)
    feed_only = sum(x[3] for x in FIXTURE)
    discovered = sum(bool(x[4]) for x in FIXTURE)
    assert feed_only == 5 and discovered == 13
    assert statuses == {"discovered_needs_receipt":12,"needs_reconciliation":1,"needs_source_access":2}
    assert completion(True,False,False) == "missing_source_not_done"
    assert completion(True,False,True) == "verified_done"
    assert completion(True,True,False) == "open"
    # Two contradictory authorities: never overwrite one with the other.
    due_evidence = {"Teams":"2026-11-03T16:00:00+08:00", "Schoology":"2026-11-04T16:00:00+08:00"}
    assert len(set(due_evidence.values())) == 2
    state = json.loads(json.dumps({"S3":{"status":classify(FIXTURE[-1]),"due_evidence":due_evidence}}))
    assert state["S3"]["status"] == "needs_reconciliation" and len(state["S3"]["due_evidence"]) == 2
    print("R43D OFFLINE FIXTURE 2026-10-25 | 15 anonymized constructed obligations / 5 LMS")
    print(f"feed-only visible: {feed_only}/15; source-audit readable: {discovered}/15; denied/uninspected: {15-discovered}/15")
    print("status distribution:",json.dumps(dict(sorted(statuses.items())),sort_keys=True))
    print("PASS: 8 contract checks (shape, platform breadth, labels, counts, expected statuses, 3 receipt cases, contradictory due dates, JSON restart)")
    print("NOT TESTED: live LMS accuracy, extraction/OCR, legal permissions, consent, actual school accounts, user timings, network and submission")

if __name__ == "__main__":
    main()

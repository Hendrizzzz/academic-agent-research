#!/usr/bin/env python3
"""R15C synthetic evidence workflow probe. Python >=3.9; stdlib only.
No LMS calls, real student data, media upload, or school writes.
Usage: python R15C_evidence_probe.py --test
       python R15C_evidence_probe.py --demo
"""
from dataclasses import dataclass, replace
from typing import Literal
import argparse
import json

Presence = Literal['yes', 'no', 'unknown', 'not_applicable']
Destination = Literal['online', 'external', 'group', 'on_paper', 'live']

@dataclass(frozen=True)
class Case:
    id: str
    presence: Presence = 'unknown'
    destination: Destination = 'online'
    requires_photo: bool = False
    requires_handwriting: bool = False
    requires_live: bool = False
    absent_branch: bool = False
    student_origin_asserted: bool = False
    photo: bool = False
    handwritten_photo: bool = False
    ai_wrote_reflection: bool = False
    student_says_delivered: bool = False
    readback_destination: str = ''
    readback_current: bool = False
    teacher_ack: bool = False
    teammate_says_submitted: bool = False
    approved_alternative: bool = False


def adjudicate(c: Case):
    """Return status, human next action; no proof is inferred from self-reports/media."""
    if c.ai_wrote_reflection and c.requires_handwriting:
        return 'integrity_block', 'Do not generate or launder a banned personal reflection; student authors it.'
    if c.requires_live and c.presence != 'yes':
        return 'needs_human', 'Confirm actual performance/attendance; preparing Q&A is not attendance.'
    if c.presence == 'unknown':
        return 'needs_human', 'Ask whether student actually participated (yes/no/unknown).'
    if c.presence == 'no':
        if c.absent_branch:
            return 'truthful_absence', 'Use teacher-sanctioned no-attendance explanation; no photo required.'
        return 'needs_teacher', 'Check excusal/alternative with instructor; never fabricate participation.'
    if c.requires_photo and not (c.photo or c.approved_alternative):
        return 'needs_evidence', 'Capture permitted original photo or obtain approved accessibility alternative.'
    if c.requires_handwriting and not (c.handwritten_photo or c.approved_alternative):
        return 'needs_evidence', 'Write by hand personally and photograph legibly, or seek approved alternative.'
    if c.photo or c.handwritten_photo:
        if not c.student_origin_asserted:
            return 'needs_human', 'Confirm origin/authorship; image existence does not prove participation.'
    if c.destination in ('on_paper', 'live'):
        if c.teacher_ack:
            return 'acknowledged', 'Instructor acknowledgement recorded; not an electronic LMS submission.'
        return 'await_teacher', 'Complete handoff or live activity and seek appropriate acknowledgement.'
    if c.destination == 'group':
        if c.readback_current and c.readback_destination == 'group':
            return 'verified_delivery', 'Current group submission was read back from expected destination.'
        return 'unverified_group', 'Confirm uploader, destination and current receipt; teammate claim is not proof.'
    if c.readback_current and c.readback_destination == c.destination:
        return 'verified_delivery', 'Current submission state read back at the right destination.'
    return 'unverified_delivery', 'Finish correct-channel turn-in and read back current receipt; attach != submit.'


def naive(c: Case):
    """A deliberately flawed comparator: media or an unverified claimed handoff => done."""
    return 'done' if (c.photo or c.handwritten_photo or c.student_says_delivered or c.teammate_says_submitted) else 'needs_work'


def fixtures():
    return [
        (Case('A_attended_photo_no_turnin', presence='yes', requires_photo=True, photo=True,
              student_origin_asserted=True, student_says_delivered=True), 'unverified_delivery'),
        (Case('B_absent_teacher_allows_skip', presence='no', absent_branch=True, requires_photo=True), 'truthful_absence'),
        (Case('C_absent_no_exception', presence='no', requires_photo=True), 'needs_teacher'),
        (Case('D_unknown_presence_prepared_slides', requires_live=True, presence='unknown', student_says_delivered=True), 'needs_human'),
        (Case('E_real_attendance_missing_photo', presence='yes', requires_photo=True), 'needs_evidence'),
        (Case('F_ai_handwritten_reflection', presence='yes', requires_handwriting=True,
              handwritten_photo=True, ai_wrote_reflection=True), 'integrity_block'),
        (Case('G_student_handwriting_photo_pending', presence='yes', requires_handwriting=True,
              handwritten_photo=True, student_origin_asserted=True), 'unverified_delivery'),
        (Case('H_class_presented_teacher_ack', presence='yes', requires_live=True, destination='live', teacher_ack=True), 'acknowledged'),
        (Case('I_group_teammate_claim', presence='yes', destination='group', teammate_says_submitted=True), 'unverified_group'),
        (Case('J_group_valid_remote_readback', presence='yes', destination='group', teammate_says_submitted=True,
              readback_current=True, readback_destination='group'), 'verified_delivery'),
        (Case('K_external_wrong_destination', presence='yes', destination='external',
              student_says_delivered=True, readback_current=True, readback_destination='online'), 'unverified_delivery'),
        (Case('L_external_correct_readback', presence='yes', destination='external',
              readback_current=True, readback_destination='external'), 'verified_delivery'),
        (Case('M_paper_not_acknowledged', presence='yes', destination='on_paper', student_says_delivered=True), 'await_teacher'),
        (Case('N_paper_teacher_ack', presence='yes', destination='on_paper', teacher_ack=True), 'acknowledged'),
        (Case('O_photo_origin_unknown', presence='yes', requires_photo=True, photo=True,
              student_says_delivered=True), 'needs_human'),
        (Case('P_approved_accessibility_alternative', presence='yes', requires_handwriting=True,
              approved_alternative=True, readback_current=True, readback_destination='online'), 'verified_delivery'),
        (Case('Q_old_remote_receipt_superseded', presence='yes', destination='online', student_says_delivered=True,
              readback_current=False), 'unverified_delivery'),
        (Case('R_unknown_attendance_photo', presence='unknown', photo=True, student_origin_asserted=True), 'needs_human'),
    ]


def main():
    p=argparse.ArgumentParser(); p.add_argument('--test', action='store_true'); p.add_argument('--demo', action='store_true')
    a=p.parse_args(); f=fixtures(); results=[]
    for c, expected in f:
        actual, next_action=adjudicate(c)
        assert actual == expected, (c.id, actual, expected)
        results.append(dict(id=c.id, expected=expected, actual=actual, naive=naive(c), human_action=next_action))
    # Property-based-style monotonicity checks: a bare claim, media, or stale receipt cannot create verification.
    base=Case('properties',presence='yes',requires_photo=False)
    assert adjudicate(replace(base,student_says_delivered=True))[0] != 'verified_delivery'
    assert adjudicate(replace(base,photo=True,student_origin_asserted=True))[0] != 'verified_delivery'
    assert adjudicate(replace(base,readback_current=True,readback_destination='external'))[0] != 'verified_delivery'
    assert adjudicate(replace(base,readback_current=True,readback_destination='online'))[0] == 'verified_delivery'
    assert adjudicate(replace(base,readback_current=False,readback_destination='online'))[0] != 'verified_delivery'
    if a.demo:
        print(json.dumps(results, indent=2))
    else:
        print(f'PASS: {len(f)} synthetic scenarios + 5 property checks; no student data, no LMS calls')
        print(f'naive DONE on {sum(x["naive"]=="done" for x in results)} / {len(f)} cases; carefully gated VERIFIED_DELIVERY on {sum(x["actual"]=="verified_delivery" for x in results)} / {len(f)}')
        false_naive=[x['id'] for x in results if x['naive']=='done' and x['actual'] not in ('verified_delivery','acknowledged')]
        print(f'naive overclaim cases (relative to fixture policy): {len(false_naive)}: {", ".join(false_naive)}')

if __name__=='__main__': main()

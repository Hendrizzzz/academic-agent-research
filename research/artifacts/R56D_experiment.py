#!/usr/bin/env python3
"""R56D isolated synthetic source-excerpt probe; no secrets, network, or LMS writes.
Code behavior is transcribed from upstream at the source blobs in the report.
This is NOT an installation or end-to-end test of any upstream project.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import json

@dataclass
class LMSCourse:
    external_id: str

@dataclass
class LMSAssignment:
    external_id: str
    course_external_id: str
    title: str
    due_at: object
    description: object
    points_possible: object
    url: object

class FakeResponse:
    def __init__(self, data, status=200):
        self._data, self.status_code = data, status
    def json(self):
        return self._data

class FakeRequests:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []
    def get(self, url, **kwargs):
        self.calls.append({'url': url, 'params': kwargs.get('params')})
        return self.responses.pop(0)

# Minimal behavioral transcription of IntelliPlan's 2026-10-25 Classroom method,
# at source blob 7cfb146a560c4e78033580de43be8ff3c2d84feb, lines 116-153.
def intelliplan_assignments(fake_requests, course):
    course_id = course.external_id.split(':', 1)[1]
    resp = fake_requests.get(f'https://classroom.googleapis.com/v1/courses/{course_id}/courseWork', headers={}, timeout=15)
    if resp.status_code != 200:
        return []
    out = []
    for w in resp.json().get('courseWork', []):
        due_at = None
        d = w.get('dueDate') or {}
        t = w.get('dueTime') or {}
        if d.get('year') and d.get('month') and d.get('day'):
            try:
                due_at = datetime(year=d['year'], month=d['month'], day=d['day'], hour=t.get('hours',23), minute=t.get('minutes',59), tzinfo=timezone.utc)
            except (TypeError, ValueError):
                due_at = None
        out.append(LMSAssignment(f"google_classroom:{course_id}:{w.get('id')}", course.external_id, w.get('title','Assignment'), due_at, w.get('description'), w.get('maxPoints'), w.get('alternateLink')))
    return out

# Exact pagination logic from ClassroomScout agents/tools.py lines 27-35;
# called with a synthetic API stub instead of Google credentials.
def classroomscout_paginate(call_fn, key, page_size):
    out = []
    token = None
    while True:
        resp = call_fn(pageSize=page_size, pageToken=token).execute()
        out.extend(resp.get(key, []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return out

class Page:
    def __init__(self, body=None, error=None):
        self.body, self.error = body, error
    def execute(self):
        if self.error:
            raise RuntimeError(self.error)
        return self.body

COURSE = LMSCourse('google_classroom:course-01')
A = {'id':'formal-1', 'title':'Lab', 'dueDate':{'year':2026,'month':11,'day':3}}
B = {'id':'formal-2', 'title':'Report', 'dueDate':{'year':2026,'month':11,'day':4}}
PAGE1 = {'courseWork':[A], 'nextPageToken':'next'}
PAGE2 = {'courseWork':[B]}

def run():
    rows = []
    def record(name, observed, expected, note):
        rows.append({'case':name,'observed':observed,'expected':expected,'pass':observed==expected,'note':note})
    fake = FakeRequests([FakeResponse(PAGE1), FakeResponse(PAGE2)])
    got = intelliplan_assignments(fake, COURSE)
    record('IntelliPlan_first_page_only',len(got),1,'The response contains nextPageToken, but only one GET is issued; expected complete count is 2.')
    record('IntelliPlan_no_pagination_request',len(fake.calls),1,'No second page request.')
    record('IntelliPlan_unknown_time_imputed',got[0].due_at.isoformat(),'2026-11-03T23:59:00+00:00','Source date has no dueTime: fake 23:59 UTC assigned.')
    for status in [403,429]:
        got = intelliplan_assignments(FakeRequests([FakeResponse({},status)]), COURSE)
        record(f'IntelliPlan_http_{status}_is_empty',len(got),0,'The caller receives [] without a coverage error in this method.')
    calls=[]
    def pages(pageSize, pageToken=None):
        calls.append(pageToken)
        return Page(PAGE1 if pageToken is None else PAGE2)
    got = classroomscout_paginate(pages,'courseWork',50)
    record('ClassroomScout_two_pages',len(got),2,'Second page traversed.')
    record('ClassroomScout_tokens',calls,[None,'next'],'Pagination token forwarded.')
    def fail_second(pageSize, pageToken=None):
        return Page(PAGE1) if pageToken is None else Page(error='403')
    try:
        classroomscout_paginate(fail_second,'courseWork',50)
        result = 'silently_returned'
    except RuntimeError:
        result = 'raised'
    record('ClassroomScout_second_page_403',result,'raised','Helper propagates error; whether full application surfaces it is untested.')
    # One deterministic anonymized 8-course fixture matching aggregate shape only.
    counts=[20,3,2,9,5,9,0,0]
    fixture={'course_ids':[f'course-{i+1:02d}' for i in range(8)],
             'formal_by_course':counts,'formal_total':sum(counts),
             'missing_labeled':14,'stream_only':1,'pdf_milestones':3,
             'conflicting_status_cases':1,'group_upload_cases':1,
             'blocked_attachment_cases':1}
    record('anonymized_fixture_formal_count',fixture['formal_total'],48,'Counts intentionally mimic one observed sample; no private item or account data.')
    record('classwork_only_misses_stream_task',fixture['stream_only'],1,'Illustrates an obligation absent from courseWork; not a live detector result.')
    record('pdf_has_independent_milestones',fixture['pdf_milestones'],3,'Fictional milestone stages must not become invented formal submissions.')
    return {'date':'2026-10-25','type':'synthetic source-excerpt probe (not upstream execution)',
            'upstream_blobs':{'IntelliPlan':'7cfb146a560c4e78033580de43be8ff3c2d84feb','ClassroomScout':'c65747e19f4f5aeb16bf519ce65fc7d9bc090279'},
            'fixture':fixture,'cases':rows,'passing':sum(c['pass'] for c in rows),'total':len(rows)}

if __name__ == '__main__':
    report=run()
    print(json.dumps(report,indent=2,ensure_ascii=False))
    if report['passing'] != report['total']:
        raise SystemExit(1)

#!/usr/bin/env python3
"""R41C standard-library synthetic UX/coverage probe, NOT a live LMS integration.
Run: python R41C_probe.py --out /tmp/r41c-preview
Creates two offline HTML form factors: a due-date calendar and an exception postcard.
"""
import argparse
import html
import json
from pathlib import Path

# Entirely synthetic source snapshots. Do not insert school account details.
SOURCES = [
    dict(key='F01', channel='coursework', label='Lab hand-in', due='2026-10-28', status='assigned', url='https://example.org/work/F01', version=1),
    dict(key='F02', channel='coursework', label='Group demo', due='2026-10-29', status='uploaded_by_teammate', url='https://example.org/work/F02', version=1),
    dict(key='S01', channel='stream', label='One-page essay described in announcement', due='2026-10-30', status='actionable_unconfirmed', url='https://example.org/stream/S01', version=1),
    dict(key='P01', channel='pdf', label='Project milestone found in guide', due='2026-11-07', status='actionable_unconfirmed', url='https://example.org/file/P01', version=1),
    dict(key='C01', channel='coursework', label='Exam: To-do says missing; detail says returned', due='2026-10-22', status='contradiction', url='https://example.org/work/C01', version=2),
    dict(key='D01', channel='drive', label='Linked rubric could not be opened', due=None, status='access_unknown', url='https://example.org/file/D01', version=None),
    dict(key='A01', channel='archive', label='Old archived course item', due='2025-05-01', status='old_archived', url='https://example.org/archive/A01', version=1),
]
# An independently authored fixture oracle, not a model extraction benchmark.
ACTIONABLE = {'F01', 'F02', 'S01', 'P01', 'C01'}
NEEDS_REVIEW = {'F02', 'S01', 'P01', 'C01', 'D01'}

CSS = '''body{font:16px/1.48 system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;background:#fcfcfb;color:#182334}h1{font-size:1.45rem}header{border-bottom:2px solid #333;padding-bottom:.6rem}article{border-bottom:1px solid #d6d9df;padding:.8rem 0}small{color:#586476}a{color:#1558a6}:focus-visible{outline:3px solid #fc9f12}strong{font-weight:700}.note{background:#f3f5f7;padding:1rem;border-left:3px solid #656565}'''

def item(item):
    return f'<article><strong>{html.escape(item["label"])}</strong><div><small>{html.escape(item["channel"])} | due {html.escape(item["due"] or "unknown")} | {html.escape(item["status"])}</small></div><a href="{html.escape(item["url"], quote=True)}">Source evidence (synthetic)</a></article>'

def wrap(title, note, items):
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+title+'</title><style>'+CSS+'</style><main><header><h1>'+title+'</h1></header><p class="note">'+note+'</p>'+''.join(item(i) for i in items)+'</main></html>'

def views(records):
    # "No-build" proxy mirrors officially documented calendars: dated formal coursework only.
    calendar = [r for r in records if r['channel']=='coursework' and r['due']]
    # Distinct form-factor: exception postcard exposes uncertainty; never claims unknown = none.
    postcard = [r for r in records if r['key'] in NEEDS_REVIEW]
    return calendar, postcard

def check():
    cal, card = views(SOURCES)
    calids={x['key'] for x in cal}; cardids={x['key'] for x in card}
    assert len(SOURCES)==7 and len(cal)==3 and len(card)==5
    assert ACTIONABLE-calids=={'S01','P01'}
    assert {'S01','P01','D01','C01','F02'} <= cardids
    assert 'A01' not in cardids
    assert all(x['status']!='turned_in' for x in card if x['key']=='F02')
    # State version changes are visible; identical versions do not produce new alerts.
    a={'key':'S01','version':1,'status':'actionable_unconfirmed'}
    b=dict(a); c=dict(a,version=2)
    changed=lambda prev,curr: any(prev[k]!=curr[k] for k in ('version','status'))
    assert not changed(a,b) and changed(a,c)
    return {'synthetic_records':len(SOURCES),'calendar_formal_dated':len(cal),
            'known_actionable_total':len(ACTIONABLE),
            'calendar_actionable_found':len(calids&ACTIONABLE),
            'calendar_omitted_actionable':sorted(ACTIONABLE-calids),
            'postcard_review_cases':len(card),'unknown_access_explicit':('D01' in cardids),
            'assertions':'passed'}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default='R41C_preview'); args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    cal,postcard=views(SOURCES)
    (out/'calendar.html').write_text(wrap('Calendar-style assignment list','Synthetic control: only dated formal coursework is present. The absence of a task here is not evidence that no task exists.',cal),encoding='utf8')
    (out/'postcard.html').write_text(wrap('Exceptions and evidence gaps','Synthetic experiment: review cross-source tasks, contradictory states, group handoff and unreadable material. No actual school data were accessed.',postcard),encoding='utf8')
    result=check(); (out/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,indent=2)); print('Offline previews:',out/'calendar.html',out/'postcard.html')
if __name__=='__main__': main()

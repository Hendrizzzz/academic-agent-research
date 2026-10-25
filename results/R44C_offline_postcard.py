#!/usr/bin/env python3
"""R44C: zero-dependency OFFLINE snapshot reader. No LMS access; sample data is synthetic.
Usage: python3 R44C_offline_postcard.py --sample --format text
       python3 R44C_offline_postcard.py --sample --format html --output postcard.html
       python3 R44C_offline_postcard.py --input snapshot.json --format html --output postcard.html
Input schema: {as_of, checked_at, sources:{channel:checked|blocked|unchecked|stale}, items:[{id,course,title,source,status,due,notes}]}.
All snapshots require explicit, consented export. No account credentials or outgoing requests.
"""
import argparse
import datetime as dt
import html
import json
from pathlib import Path

CHANNELS = ('formal', 'stream', 'materials', 'comments', 'external')

def sample():
    items = []
    for n in range(48):
        items.append(dict(id=f'F{n+1}', course=f'Course {n%8+1}',
                          title=f'Synthetic formal item {n+1}', source='formal',
                          status=('missing' if n < 14 else 'submitted'),
                          due=None, notes='Synthetic; not a real student record'))
    items += [
        dict(id='S1', course='Course 6', title='Announcement-only short essay',
             source='stream', status='announced', due='2026-10-30',
             notes='No formal card; review human-authored work rules'),
        dict(id='P1', course='Course 4', title='Project proposal phase',
             source='materials', status='planned', due='2026-11-03',
             notes='PDF-derived staged requirement; attachment not independently fetched'),
        dict(id='G1', course='Course 7', title='Team-upload ownership check',
             source='formal', status='group_unverified', due=None,
             notes='One teammate upload is not each member receipt'),
        dict(id='C1', course='Course 5', title='Conflicting graded/detail vs todo',
             source='formal', status='conflict', due=None,
             notes='Do not auto-classify as missing'),
        dict(id='E1', course='Course 3', title='External form needs manual proof',
             source='external', status='manual', due=None,
             notes='External form receipt required; do not claim submission'),
    ]
    return dict(as_of='2026-10-25', checked_at='2026-10-25',
                sources=dict(formal='checked', stream='checked', materials='blocked',
                             comments='unchecked', external='unchecked'), items=items)

def summarize(data):
    channels = {key:data['sources'].get(key, 'unchecked') for key in CHANNELS}
    unknown = [k for k, v in channels.items() if v != 'checked']
    checked_date = dt.date.fromisoformat(data['checked_at'])
    as_of = dt.date.fromisoformat(data['as_of'])
    age = (as_of - checked_date).days
    if age > 1:
        unknown.append(f'snapshot aged {age} days')
    records = data['items']
    action = [x for x in records if x['status'] in ('announced','planned','manual','group_unverified','conflict')]
    # Evidence from material source is never validated when materials is blocked.
    return dict(formal_count=sum(x['source']=='formal' and x['id'].startswith('F') for x in records),
                missing=sum(x['status']=='missing' for x in records),
                action=action, unknown=unknown, channels=channels, age=age,
                as_of=data['as_of'])

def text_view(s):
    lines = [f'COURSEWORK PROOF POSTCARD (snapshot {s["as_of"]}; {s["age"]}d old)',
             f'{s["formal_count"]} formal cards in sample | {s["missing"]} shown missing',
             'NOT ALL CLEAR' if s['unknown'] else 'Scanned channels checked; still review source facts',
             'Coverage: '+', '.join(f'{k}={v}' for k,v in s['channels'].items()),
             'Unverified: '+(', '.join(s['unknown']) if s['unknown'] else 'none'),
             'Review next (evidence not equal to completion):']
    lines += [f'- {x["title"]} [{x["status"]}]: {x["notes"]}' for x in s['action']]
    lines += ['No submission, parent sharing, LMS read, translation or AI occurred.']
    return '\n'.join(lines)+'\n'

def html_view(s):
    e = html.escape
    rows = ''.join(f'<li><strong>{e(x["title"])}</strong> '
                   f'({e(x["status"])}) — {e(x["notes"])}</li>' for x in s['action'])
    coverage = ''.join(f'<li>{e(k)}: {e(v)}</li>' for k,v in s['channels'].items())
    unknown = ', '.join(s['unknown']) or 'none'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Coursework proof postcard — offline snapshot</title>
<style>:root{{color-scheme:light dark}}body{{font:1.1rem/1.55 system-ui,sans-serif;max-width:46rem;margin:1.5rem auto;padding:0 1rem}}
:focus-visible{{outline:3px solid currentColor;outline-offset:3px}}h1{{line-height:1.15}}button{{min-height:44px;min-width:44px;padding:0.6rem 1rem;font:inherit}}li{{margin-bottom:.5rem}}
@media (prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}</style></head>
<body><header><h1>Coursework proof postcard</h1><p>Offline snapshot from {e(s['as_of'])}; {s['age']} days old.</p></header>
<main><section aria-labelledby="overview"><h2 id="overview">What is known</h2>
<p><strong>{s['formal_count']} formal cards</strong> in sample; <strong>{s['missing']} shown missing</strong>.</p>
<p role="status"><strong>{'NOT ALL CLEAR' if s['unknown'] else 'Scanned channels checked; verify original records'}</strong>.</p>
<p>Unverified: {e(unknown)}.</p></section>
<section aria-labelledby="next"><h2 id="next">What needs a human check</h2><ul>{rows}</ul></section>
<section aria-labelledby="sources"><h2 id="sources">Coverage receipts</h2><ul>{coverage}</ul></section></main>
<footer><p>No school access, submission or data sharing occurred. Not a live Classroom result.</p></footer></body></html>'''

def main():
    p = argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--sample',action='store_true')
    group.add_argument('--input',type=Path)
    p.add_argument('--format',choices=('text','html'),default='text')
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    data=sample() if args.sample else json.loads(args.input.read_text(encoding='utf-8'))
    out=text_view(summarize(data)) if args.format=='text' else html_view(summarize(data))
    if args.output: args.output.write_text(out,encoding='utf-8')
    else: print(out,end='')

if __name__=='__main__': main()

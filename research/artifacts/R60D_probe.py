#!/usr/bin/env python3
"""R60D synthetic read-only extraction ablation. No real Classroom login/data.
Run: pip install playwright==1.57.0 && python -m playwright install chromium
     python research/artifacts/R60D_probe.py
Or: R60D_CHROMIUM=/usr/bin/chromium python research/artifacts/R60D_probe.py
"""
import json
import os
from playwright.sync_api import sync_playwright

TASKS = {
    "F1": ("Formal lab report", "/task/F1"),
    "F2": ("Team presentation", "/task/F2"),
    "S1": ("Stream-only reflection", "/stream/S1"),
    "P1": ("Project approval milestone", "/pdf/P1"),
}

def article(task, redesigned=False, hidden=False):
    title, href = TASKS[task]
    cls = 'tile-z renamed-link' if redesigned else 'task-card'
    linkcls = 'new-title' if redesigned else 'task-title'
    attr = ' aria-hidden="true"' if hidden else ''
    return f'<article class="{cls}" aria-label="{task}: {title}"{attr}><a class="{linkcls}" href="{href}">{title}</a></article>'

def html_for(case):
    if case == 'login_blocked':
        return '<html><main><h1>Sign in to your school account</h1></main></html>'
    redesigned = case == 'css_renamed'
    body = article('F1', redesigned)
    if case not in ('lazy_before', 'lazy_after'):
        body += article('F2', redesigned, hidden=case == 'aria_hidden')
    if case in ('lazy_before', 'lazy_after'):
        body += """<button id='more' onclick='document.getElementById("items").insertAdjacentHTML("beforeend", `<article class="task-card" aria-label="F2: Team presentation"><a class="task-title" href="/task/F2">Team presentation</a></article>`);this.remove()'>Load more</button>"""
    return f'<html><body><main><section id="items">{body}</section></main></body></html>'

def paths_to_ids(hrefs):
    return sorted(set(href.rsplit('/', 1)[-1] for href in hrefs if href and '/' in href))

def css_extract(page):
    return paths_to_ids(page.locator('.task-card a.task-title').evaluate_all('(nodes) => nodes.map(n => n.getAttribute("href"))'))

def role_extract(page):
    hrefs = []
    for item in page.get_by_role('article').all():
        for link in item.get_by_role('link').all():
            hrefs.append(link.get_attribute('href'))
    return paths_to_ids(hrefs)

# These are seeded, simulated API families and PDF text, not live OAuth queries.
GOLD = {
    'baseline': ['F1', 'F2'],
    'css_renamed': ['F1', 'F2'],
    'lazy_before': ['F1', 'F2'],
    'lazy_after': ['F1', 'F2'],
    'aria_hidden': ['F1', 'F2'],
    'cross_channel': ['F1', 'F2', 'S1', 'P1'],
    'login_blocked': ['F1'],
}

def feed(case):
    if case == 'login_blocked':
        return {'coursework': [], 'announcements': [], 'pdf_text': [], 'coverage': 'auth_denied'}
    return {'coursework': ['F1', 'F2'],
            'announcements': ['S1'] if case == 'cross_channel' else [],
            'pdf_text': ['P1'] if case == 'cross_channel' else [],
            'coverage': 'synthetic_seeded'}

def main():
    rows = []
    with sync_playwright() as p:
        kwargs = {'headless': True}
        if os.getenv('R60D_CHROMIUM'):
            kwargs['executable_path'] = os.environ['R60D_CHROMIUM']
        browser = p.chromium.launch(**kwargs)
        page = browser.new_page()
        for case in GOLD:
            page.set_content(html_for(case))
            if case == 'lazy_after':
                page.get_by_role('button', name='Load more').click()
            f = feed(case)
            found = {
                'css': css_extract(page),
                'role': role_extract(page),
                'api_two_feeds': sorted(set(f['coursework'] + f['announcements'])),
                'hybrid_with_pdf': sorted(set(f['coursework'] + f['announcements'] + f['pdf_text'])),
            }
            rows.append({'case': case, 'gold': GOLD[case], 'found': found,
                         'coverage': f['coverage'],
                         'missing': {k: sorted(set(GOLD[case])-set(v)) for k,v in found.items()},
                         'extras': {k: sorted(set(v)-set(GOLD[case])) for k,v in found.items()}})
        browser.close()
    totals = {}
    for method in ('css', 'role', 'api_two_feeds', 'hybrid_with_pdf'):
        tp = sum(len(set(r['gold']) & set(r['found'][method])) for r in rows)
        gold = sum(len(r['gold']) for r in rows)
        fp = sum(len(r['extras'][method]) for r in rows)
        totals[method] = {'recalled': tp, 'gold': gold, 'recall': round(tp/gold,3), 'false_positives': fp}
    conflict = {'todo': 'NOT_TURNED_IN', 'detail': 'GRADED',
                'chosen': 'GRADED', 'conflict': True}
    print(json.dumps({'kind': 'R60D_OFFLINE_SYNTHETIC', 'engine': 'Playwright Chromium',
                      'cases': rows, 'totals': totals,
                      'status_reconciliation': conflict}, indent=2, sort_keys=True))
    assert next(r for r in rows if r['case']=='css_renamed')['found']['css']==[]
    assert next(r for r in rows if r['case']=='css_renamed')['found']['role']==['F1','F2']
    assert next(r for r in rows if r['case']=='lazy_before')['found']['role']==['F1']
    assert next(r for r in rows if r['case']=='lazy_after')['found']['role']==['F1','F2']
    assert next(r for r in rows if r['case']=='aria_hidden')['found']['role']==['F1']
    assert next(r for r in rows if r['case']=='cross_channel')['found']['api_two_feeds']==['F1','F2','S1']
    assert next(r for r in rows if r['case']=='login_blocked')['coverage']=='auth_denied'
    print('ASSERTIONS: 7/7 PASS')

if __name__=='__main__':
    main()

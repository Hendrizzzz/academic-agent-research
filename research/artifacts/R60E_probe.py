#!/usr/bin/env python3
"""R60E: eight local synthetic browser probes. No network, student data or LMS access.
Run: python R60E_probe.py [--demo research/artifacts/R60E_demo.html]
Requires Python playwright and /usr/bin/chromium (adjust executable_path for OS).
"""
import json
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def card(title, body, klass="assignment-card"):
    return f'<article role="article" class="{klass}" aria-label="{title}"><h2>{title}</h2><p>{body}</p></article>'
def html(body):
    return f'<!doctype html><html lang="en"><main>{body}</main></html>'
a=card("Lab report","Due Oct 30")
b=card("One-page essay","Due Nov 2","stream-post")
CASES={
 "baseline": html(a+b),
 "css_rename": html(card("Lab report","Due Oct 30","tile-v9")+card("One-page essay","Due Nov 2","post-v9")),
 "semantics_removed": html('<div><h2>Lab report</h2><p>Due Oct 30</p></div><div><h2>One-page essay</h2><p>Due Nov 2</p></div>'),
 "cancelled_post": html(card("No essay","No essay is due Friday; earlier instructions were canceled.","stream-post")),
 "canvas_only": html('<canvas id="c" width="400" height="90"></canvas><script>let c=document.getElementById("c").getContext("2d");c.font="20px sans-serif";c.fillText("Essay due Nov 2",10,40)</script>'),
 "collapsed": html(a+'<button onclick="document.getElementById(\'extra\').hidden=false">Show more</button><section hidden id="extra">'+b+'</section>'),
 "status_conflict": html(card("Lab report","Status: missing")+card("Lab report","Status: turned in","status-detail")),
 "pdf_link_only": html('<a href="guide.pdf">Project guide PDF</a><p>Milestones only in linked PDF.</p>'),
}
expected={"baseline":2,"css_rename":2,"semantics_removed":2,"cancelled_post":0,"canvas_only":1,"collapsed":2,"status_conflict":1,"pdf_link_only":1}
def run(demo=None):
    records=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,executable_path="/usr/bin/chromium",args=["--no-sandbox"])
        page=browser.new_page(viewport={"width":1260,"height":860})
        for name,source in CASES.items():
            page.set_content(source)
            css=page.locator(".assignment-card").count()
            roles=page.get_by_role("article").count()
            lexical=len(re.findall(r"\bdue\b",page.locator("main").inner_text(),re.I))
            expanded=None
            if name=="collapsed":
                page.get_by_role("button",name="Show more").click()
                expanded=page.get_by_role("article").count()
            records.append(dict(case=name,expected_unique_tasks=expected[name],class_selector=css,aria_article_candidates=roles,lexical_due_mentions=lexical,after_expand=expanded))
        by={r["case"]:r for r in records}
        assert [(by[n]["class_selector"],by[n]["aria_article_candidates"]) for n in ["baseline","css_rename","semantics_removed"]]==[(1,2),(0,2),(0,0)]
        assert by["cancelled_post"]["aria_article_candidates"]==1 # false positive
        assert by["canvas_only"]["aria_article_candidates"]==0
        assert (by["collapsed"]["aria_article_candidates"],by["collapsed"]["after_expand"])==(1,2)
        assert by["status_conflict"]["aria_article_candidates"]==2 # duplicate same task with contradicting states
        assert by["pdf_link_only"]["aria_article_candidates"]==0
        if demo:
            page.set_content(Path(demo).read_text(encoding="utf-8"))
            assert page.get_by_role("heading",name="Evidence Tripwire").count()==1
            page.get_by_role("button",name="Exam status conflict").click()
            assert "Direct detail disagrees with overview" in page.locator("#evidence").inner_text()
            page.get_by_role("tab",name="Coverage").click()
            assert page.get_by_text("Linked PDFs: not inspected").count()==1
            print("UI interaction: PASS")
        browser.close()
    print(json.dumps(records,indent=2))
    print("PASS: eight deterministic browser cases; candidate counts are not accuracy metrics.")
if __name__=="__main__":
    run(sys.argv[sys.argv.index("--demo")+1] if "--demo" in sys.argv else None)

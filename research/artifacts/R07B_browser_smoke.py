"""R07B synthetic DOM/profile smoke test. No live site, school data or network.
Run: python R07B_browser_smoke.py ; requires python playwright and /usr/bin/chromium.
"""
from tempfile import TemporaryDirectory
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

HTML = '''<!doctype html><title>Fictional LMS fixture</title>
<section id="classwork"><article data-task="formal-A">Upload report</article>
<article data-task="formal-B">Research question</article></section>
<section id="stream"><p data-task="stream-essay">One-page essay due externally</p></section>
<section id="todo"><p data-id="exam" data-state="missing">Exam</p></section>
<section id="detail"><p data-id="exam" data-state="graded">Exam</p></section>
<a data-file-status="403" href="#blocked">Linked rubric unavailable</a>'''
checks={"scope":"synthetic local HTML only; no network/site auth/focus measured"}
with TemporaryDirectory(prefix="r07b-fixture-") as d, sync_playwright() as pw:
    def profile(name):
        return pw.chromium.launch_persistent_context(str(Path(d)/name),
            executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
    a=profile("A")
    page=a.new_page();page.set_content(HTML)
    checks["formal_cards"]=page.locator("#classwork [data-task]").count()
    checks["stream_tasks"]=page.locator("#stream [data-task]").count()
    checks["conflicting_states_retained"]=sorted(page.locator('[data-id="exam"]').evaluate_all(
      "els => els.map(x => x.dataset.state)"))==["graded","missing"]
    checks["inaccessible_attachment_flagged"]=page.locator('[data-file-status="403"]').count()==1
    a.add_cookies([{"name":"demo","value":"synthetic-login", "url":"https://fictional-lms.invalid/",
                    "expires":1893456000}])
    checks["cookie_added"]=len(a.cookies("https://fictional-lms.invalid/"))==1
    a.close()
    a2=profile("A")
    checks["profile_persistence_after_restart"]=len(a2.cookies("https://fictional-lms.invalid/"))==1
    a2.close()
    b=profile("B")
    checks["separate_profile_no_leakage"]=len(b.cookies("https://fictional-lms.invalid/"))==0
    b.close()
print(json.dumps(checks,indent=2,sort_keys=True))
assert checks["formal_cards"]==2 and checks["stream_tasks"]==1
assert all(checks[k] for k in ("conflicting_states_retained","inaccessible_attachment_flagged",
  "cookie_added","profile_persistence_after_restart","separate_profile_no_leakage"))

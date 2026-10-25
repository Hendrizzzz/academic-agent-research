#!/usr/bin/env python3
"""R59E synthetic, OFFLINE claim-receipt mutation probe. No network, dependencies or real student data.
Run: python3 R59E_receipt_probe.py
This is NOT a production HTML extractor or HTTP/robots client.
"""
import hashlib
import html
import json
import re
from html.parser import HTMLParser

class ArticleText(HTMLParser):
    """Toy extractor for deterministic fixtures; not sufficient for modern sites."""
    def __init__(self):
        super().__init__()
        self.article_depth = 0
        self.hidden_depth = 0
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == "article": self.article_depth += 1
        if tag in ("script", "style", "nav", "footer", "header"):
            self.hidden_depth += 1
    def handle_endtag(self, tag):
        if tag == "article": self.article_depth = max(0, self.article_depth-1)
        if tag in ("script", "style", "nav", "footer", "header"):
            self.hidden_depth = max(0, self.hidden_depth-1)
    def handle_data(self, data):
        if self.article_depth and not self.hidden_depth:
            self.parts.append(data)

def normalize(s):
    return " ".join(html.unescape(s).split()).casefold()

def text_from_html(s):
    p=ArticleText(); p.feed(s)
    return normalize(" ".join(p.parts))

def hash_text(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]

def inspect(old_html, new_html, anchor, *, http_status=200):
    """Receipt/state categorizer: UNKNOWN is never synonymous with no changes."""
    old = text_from_html(old_html)
    new = text_from_html(new_html) if http_status == 200 else ""
    if http_status in (401,403,429): return "BLOCKED_OR_RATE_LIMITED"
    if http_status >= 500: return "RETRY_LATER"
    if not new: return "NOT_EXTRACTABLE"
    if old == new: return "UNCHANGED"
    if normalize(anchor) in new: return "CONTENT_CHANGED_ANCHOR_INTACT"
    return "CLAIM_ANCHOR_LOST_REVIEW"

BASE = "<header>Menu A</header><article><h1>Guidelines</h1><p>Deadline is November 3.</p><p>Use a PDF.</p></article>"
CASE = [
    ("unchanged", BASE, 200, "UNCHANGED"),
    ("navigation_only", BASE.replace("Menu A", "Menu B"), 200, "UNCHANGED"),
    ("whitespace_only", BASE.replace("Deadline is November 3.", "Deadline  is  November  3."), 200, "UNCHANGED"),
    ("uncited_article_change", BASE.replace("Use a PDF.", "Use a PDF or DOCX."), 200, "CONTENT_CHANGED_ANCHOR_INTACT"),
    ("material_change_stale_etag", BASE.replace("November 3", "November 5"), 200, "CLAIM_ANCHOR_LOST_REVIEW"),
    ("js_app_shell", "<div id='app'></div><script>renderLater()</script>", 200, "NOT_EXTRACTABLE"),
    ("restricted_page", "<h1>Sign in to read</h1>", 403, "BLOCKED_OR_RATE_LIMITED"),
    ("semantic_paraphrase_false_alarm", BASE.replace("Deadline is November 3.", "The deadline falls on 3 November."), 200, "CLAIM_ANCHOR_LOST_REVIEW"),
]

def run():
    print("R59E offline synthetic receipt test; anchor=Deadline is November 3.")
    passes=0
    for name, new, status, expected in CASE:
        observed=inspect(BASE,new,"Deadline is November 3.",http_status=status)
        ok=observed == expected
        passes+=ok
        print(json.dumps({"case":name,"expected":expected,"observed":observed,"pass":ok}))
    print(json.dumps({"passed":passes,"total":len(CASE),"not_proven":"real-network, robots, rendering, PDF, publisher truth, semantic equivalence"}))
    assert passes == len(CASE)

if __name__ == '__main__': run()

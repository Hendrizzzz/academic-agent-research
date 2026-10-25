#!/usr/bin/env python3
"""R28C zero-cash SOURCE-COVERAGE prototype. Synthetic data only; no LMS login/network use.
Run: python R28C_cost_probe.py --self-test
     python R28C_cost_probe.py --digest
     python R28C_cost_probe.py --serve  # localhost:8765, GET only; Ctrl+C to stop
"""
import argparse
import hashlib
import html
import json
import sqlite3
import tempfile
import time
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

def fixture():
    """8 anonymized courses; 48 formal cards; 14 shown missing; 1 Stream-only task."""
    cards = []
    for n in range(48):
        cards.append(dict(id=f"cw-{n:02d}", channel="Classwork", course=f"Course {n % 8 + 1}",
                          title=f"Formal task {n + 1}", status="MISSING" if n < 14 else "ASSIGNED",
                          due="2026-10-30" if n % 5 == 0 else None))
    cards[0]["detail_status"] = "TURNED_IN"  # deliberate disagreement
    cards[1]["group_only"] = True
    cards += [
        dict(id="stream-essay", channel="Stream", course="Course 7",
             title="One-page essay", status="UNVERIFIED", due="2026-10-30"),
        dict(id="pdf-milestone", channel="PDF", course="Course 5",
             title="Project milestone", status="UNVERIFIED", due="2026-11-12"),
    ]
    coverage = {"Classwork": "CHECKED synthetic", "Stream": "CHECKED synthetic",
                "PDF": "CHECKED synthetic excerpt only", "Drive": "BLOCKED simulated 403",
                "comments": "NOT CHECKED", "external Forms": "NOT CHECKED"}
    return cards, coverage

def upsert(conn, cards):
    conn.execute("""CREATE TABLE IF NOT EXISTS items (
        id TEXT PRIMARY KEY, payload TEXT NOT NULL, digest TEXT NOT NULL)""")
    changed = 0
    for c in cards:
        payload = json.dumps(c, sort_keys=True)
        digest = hashlib.sha256(payload.encode()).hexdigest()
        old = conn.execute("SELECT digest FROM items WHERE id=?", (c["id"],)).fetchone()
        if old is None or old[0] != digest:
            conn.execute("INSERT OR REPLACE INTO items VALUES (?, ?, ?)",
                         (c["id"], payload, digest))
            changed += 1
    conn.commit()
    return changed

def snapshot(conn, coverage):
    cards = [json.loads(row[0]) for row in conn.execute("SELECT payload FROM items ORDER BY id")]
    formal = [c for c in cards if c["channel"] == "Classwork"]
    discrepancies = [c["id"] for c in cards
                     if c.get("detail_status") and c["detail_status"] != c["status"]]
    return dict(formal=len(formal), all_items=len(cards),
                shown_missing=sum(c["status"] == "MISSING" for c in formal),
                nonformal=[c["id"] for c in cards if c["channel"] != "Classwork"],
                discrepancies=discrepancies, group_review=[c["id"] for c in cards if c.get("group_only")],
                coverage=coverage, cards=cards, claim_complete=False)

def make_html(s):
    entries = "".join(
        "<li><strong>" + html.escape(c["title"]) + "</strong> — " +
        html.escape(c["channel"]) + " / " + html.escape(c["status"]) +
        (" / due " + html.escape(c["due"]) if c.get("due") else "") + "</li>"
        for c in s["cards"])
    covered = "".join("<li>" + html.escape(k) + ": " + html.escape(v) + "</li>"
                      for k, v in s["coverage"].items())
    return ("""<!doctype html><html lang="en"><meta charset="utf-8">
<title>R28C local source receipt</title><meta name="viewport" content="width=device-width">
<style>body{font:16px system-ui;max-width:740px;margin:2em auto;padding:0 1em;
background:#fcfcfc;color:#212121;line-height:1.5}li{margin:.4em 0}
.warning{border-left:4px solid #a44;padding:.7em;background:#fff0ed}
h1,h2{line-height:1.2}</style>
<h1>Coverage receipt — synthetic demonstration</h1>
<p class="warning" role="status">NOT ALL CLEAR. Blocked or unchecked sources,
and a conflicting submission status require review. Never an auto-submission receipt.</p>
<p>Formal: """+str(s["formal"])+"""; shown missing: """+str(s["shown_missing"])+
"""; extra non-card items: """+str(len(s["nonformal"]))+"""</p>
<h2>Source status</h2><ul>"""+covered+"""</ul>
<h2>All items (no school data)</h2><ul>"""+entries+"""</ul></html>""")

def handler_for(s):
    page = make_html(s).encode("utf-8")
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        def do_POST(self):
            self.send_error(405, "Read-only demonstration")
        def log_message(self, *args):
            pass
    return Handler

def main():
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--self-test", action="store_true")
    group.add_argument("--digest", action="store_true")
    group.add_argument("--serve", action="store_true")
    args = ap.parse_args()
    cards, coverage = fixture()
    with tempfile.TemporaryDirectory(prefix="r28c-") as directory:
        db = Path(directory) / "state.sqlite"
        with sqlite3.connect(db) as conn:
            assert upsert(conn, cards) == 50
            assert upsert(conn, cards) == 0  # unchanged polling costs zero classifier calls
        with sqlite3.connect(db) as conn:  # session/process-style database reopen
            s = snapshot(conn, coverage)
            assert (s["formal"], s["all_items"], s["shown_missing"]) == (48, 50, 14)
            assert s["nonformal"] == ["pdf-milestone", "stream-essay"] or set(s["nonformal"]) == {"pdf-milestone", "stream-essay"}
            assert s["discrepancies"] == ["cw-00"]
            assert "BLOCKED" in s["coverage"]["Drive"] and not s["claim_complete"]
            if args.self_test:
                with sqlite3.connect(db) as conn2:
                    revised = [dict(c) for c in cards]
                    revised[-1]["due"] = "2026-11-13"
                    assert upsert(conn2, revised) == 1
                    assert upsert(conn2, revised) == 0
                server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(s))
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                t0 = time.perf_counter()
                with urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/", timeout=3) as resp:
                    page = resp.read().decode("utf-8")
                    assert resp.status == 200
                ms = (time.perf_counter() - t0) * 1000
                assert all(v in page for v in ("One-page essay", "Project milestone", "BLOCKED", "NOT ALL CLEAR"))
                try:
                    urllib.request.urlopen(urllib.request.Request(
                        f"http://127.0.0.1:{server.server_port}/", data=b"submit=1"), timeout=3)
                    raise AssertionError("POST unexpectedly succeeded")
                except urllib.error.HTTPError as e:
                    assert e.code == 405
                server.shutdown()
                server.server_close()
                print(json.dumps({"fixture":"synthetic", "formal_cards":48,"baseline_card_only":48,
                     "covered_items":50,"stream_only":1,"pdf_milestone":1,
                     "shown_missing":14,"status_disagreements":1,"group_review":1,
                     "incomplete_sources":2,"initial_changes":50,"repeat_changes":0,
                     "edit_changes":1,"http_status":200,"post_status":405,
                     "loopback_get_ms":round(ms,2),"tests":"PASS"},indent=2))
            elif args.digest:
                print(f"NOT ALL CLEAR | {s['formal']} formal, {s['shown_missing']} shown missing, "
                      f"{len(s['nonformal'])} non-card, {len(s['discrepancies'])} status conflict")
                for k, v in s["coverage"].items():
                    print(f"{k}: {v}")
                print("Follow source links manually; this synthetic demo never submits.")
            else:
                server = ThreadingHTTPServer(("127.0.0.1", 8765), handler_for(s))
                print("Read-only synthetic local UI: http://127.0.0.1:8765/")
                try:
                    server.serve_forever()
                except KeyboardInterrupt:
                    pass
                finally:
                    server.server_close()

if __name__ == "__main__":
    main()

"""R24A: offline synthetic coverage-receipt/localhost persistence probe.

Run: python R24A_local_probe.py --self-test
UI:  python R24A_local_probe.py --serve --db ./r24a-synthetic.sqlite3
No LMS/network login, scraping, AI calls, or real student data.
"""
import argparse
import html
import json
import sqlite3
import tempfile
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SYNTHETIC = [
    ("Classwork", "formal-task", "seen", "Card 1", "2026-10-25"),
    ("Stream", "stream-only", "seen", "Essay noted only in announcement", "2026-10-25"),
    ("Attachment", "pdf-milestone", "blocked", "Milestone PDF access blocked", "2026-10-24"),
    ("To-do", "status-conflict", "conflict", "Not turned in vs graded detail", "2026-10-25"),
]


def init_db(db_path):
    con = sqlite3.connect(db_path)
    con.execute("CREATE TABLE IF NOT EXISTS source_receipts (channel TEXT, kind TEXT UNIQUE, state TEXT, note TEXT, seen TEXT)")
    con.executemany("INSERT OR IGNORE INTO source_receipts VALUES (?,?,?,?,?)", SYNTHETIC)
    con.commit()
    con.close()


def read_rows(db_path):
    con = sqlite3.connect(db_path)
    rows = con.execute("SELECT channel, kind, state, note, seen FROM source_receipts ORDER BY rowid").fetchall()
    con.close()
    return rows


def render(db_path):
    rows = read_rows(db_path)
    incomplete = any(r[2] != "seen" for r in rows)
    tr = "".join("<tr>" + "".join("<td>" + html.escape(str(x)) + "</td>" for x in r) + "</tr>" for r in rows)
    return ("<!doctype html><html lang='en'><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>R24A synthetic coverage receipt</title><style>"
            "body{font:16px system-ui;max-width:800px;margin:2em auto;padding:0 1em}"
            "table{border-collapse:collapse;width:100%}td,th{border:1px solid #aaa;padding:.5em;text-align:left}"
            ".warning{font-weight:bold}</style><main><h1>Source coverage receipt — synthetic</h1>"
            f"<p class='warning'>Coverage: {'INCOMPLETE / CONFLICTING' if incomplete else 'complete for sampled sources'}</p>"
            "<p>No live Classroom access. Not a verified assignment list.</p>"
            "<table><thead><tr><th>Channel</th><th>Case</th><th>State</th><th>Note</th><th>Last seen</th></tr>"
            f"</thead><tbody>{tr}</tbody></table></main></html>")


def server(db_path):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return
            payload = render(db_path).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        def log_message(self, *_):
            pass
    return ThreadingHTTPServer(("127.0.0.1", 0), Handler)


def self_test():
    with tempfile.TemporaryDirectory() as d:
        p = str(Path(d) / "receipts.sqlite3")
        init_db(p)
        before = read_rows(p)
        init_db(p)  # simulate restart of producer; no duplicate events
        after = read_rows(p)
        assert len(before) == len(after) == 4
        assert before == after
        assert any(row[1] == "stream-only" for row in after)
        assert any(row[2] == "blocked" for row in after)
        assert any(row[2] == "conflict" for row in after)
        page = render(p)
        assert "INCOMPLETE / CONFLICTING" in page
        assert "No live Classroom access" in page
        httpd = server(p)
        assert httpd.server_address[0] == "127.0.0.1"
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{httpd.server_port}/") as resp:
                assert resp.status == 200
                assert b"stream-only" in resp.read()
        finally:
            httpd.shutdown()
            httpd.server_close()
            th.join(timeout=5)
    print(json.dumps({"tests":"PASS","cases":7,"synthetic_rows":4,"bind":"127.0.0.1","scope":"Linux Python runtime only; no real browser/OS/installer/auth tests"}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--self-test", action="store_true")
    cli.add_argument("--serve", action="store_true")
    cli.add_argument("--db", default="./r24a-synthetic.sqlite3")
    args = cli.parse_args()
    if args.self_test:
        self_test()
    elif args.serve:
        init_db(args.db)
        srv = server(args.db)
        print(f"Synthetic UI at http://127.0.0.1:{srv.server_port}/ (Ctrl-C to stop)")
        srv.serve_forever()
    else:
        cli.print_help()

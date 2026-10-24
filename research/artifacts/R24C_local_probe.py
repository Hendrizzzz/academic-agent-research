#!/usr/bin/env python3
"""R24C synthetic-only, read-only student coverage proof: CLI or localhost UI.
No OAuth, cookies, LMS network, school content, AI provider or submission capability.
python3 R24C_local_probe.py --cli
python3 R24C_local_probe.py --serve --port 8765
"""
import argparse
import html
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def fixture():
    return {
        "provenance": "SYNTHETIC: invented labels, de-identified counts from dated case; not live school data",
        "courses": 8,
        "formal": [{"id": f"f{i:02}", "name": f"Formal card {i:02}",
                    "badge": "Missing" if i <= 14 else "Other"} for i in range(1, 49)],
        "evidence": [
            {"id": "stream", "label": "Stream-only writing task", "channel": "Stream", "status": "unverified", "source": "stream/post/synthetic"},
            {"id": "pdf", "label": "Future staged project", "channel": "Linked PDF", "status": "milestone needs reconciliation", "source": "linked-pdf/synthetic"},
            {"id": "status", "label": "Conflicting To-do vs detail status", "channel": "Classwork", "status": "conflicting", "source": "classwork/detail/synthetic"},
            {"id": "team", "label": "One teammate uploaded shared artifact", "channel": "Submission", "status": "individual receipt unverified", "source": "submission/synthetic"},
        ],
        "channels": [
            {"name": "Classwork", "state": "checked"},
            {"name": "Stream", "state": "checked"},
            {"name": "Comments", "state": "not checked"},
            {"name": "Linked PDFs", "state": "blocked"},
            {"name": "Submission receipt", "state": "partial"},
            {"name": "External forms", "state": "unknown"},
        ],
    }


def evaluate(data):
    formal = data["formal"]
    observed = len(formal)
    missing = sum(x["badge"] == "Missing" for x in formal)
    gaps = [x["name"] for x in data["channels"] if x["state"] != "checked"]
    unresolved = [x["id"] for x in data["evidence"] if x["status"] != "verified"]
    return {"formal_cards_observed": observed, "displayed_missing": missing,
            "source_gaps": gaps, "unresolved": unresolved,
            "verdict": "INCOMPLETE — do not claim all clear" if gaps or unresolved else "Observed sources checked — not a guarantee of exhaustive LMS coverage"}


def snapshot():
    data = fixture()
    return {"fixture": data, "evaluation": evaluate(data)}


def render(snap):
    d, e = snap["fixture"], snap["evaluation"]
    v = html.escape
    channels = "".join(f'<li><strong>{v(x["name"])}</strong><span>{v(x["state"])}</span></li>' for x in d["channels"])
    evidence = "".join(f'<article><p class="kicker">{v(x["channel"])}</p><h3>{v(x["label"])}</h3><p>{v(x["status"])}</p><small>Source key: {v(x["source"])}</small></article>' for x in d["evidence"])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>R24C coverage desk · synthetic</title><style>
:root{{font-family:system-ui,sans-serif;color-scheme:light;background:#f4f5f3;color:#1c2926}}
*{{box-sizing:border-box}} body{{margin:0}} main{{max-width:1000px;margin:0 auto;padding:32px 20px}}
header{{display:flex;align-items:center;justify-content:space-between;gap:15px;flex-wrap:wrap}}
nav a{{color:#0c564a}} .brand{{font-weight:800;letter-spacing:.08em;font-size:.75rem}}
h1{{font-size:clamp(1.8rem,5vw,3rem);margin:25px 0 4px}} .subtitle{{color:#4e605b}}
.warning{{border-left:5px solid #9b5a1a;background:#fff8ef;padding:15px 18px;border-radius:6px;margin:26px 0}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}}
.metrics section,article,.panel{{background:white;border:1px solid #d9dfdb;border-radius:12px;padding:16px}}
.metrics strong{{font-size:2rem;display:block}}.metrics small,small{{color:#51635a}}
.columns{{display:grid;grid-template-columns:1fr 1.3fr;gap:16px;margin-top:24px}}
ul{{padding:0;list-style:none}}li{{display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-bottom:1px solid #d9dfdb}}
li span{{color:#7b430a}}article{{margin-bottom:10px}} article h3{{margin:.2rem 0}} article p{{margin:.4rem 0}} .kicker{{font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:#0b6452}}
footer{{margin-top:24px;font-size:.85rem;color:#51635a}}@media(max-width:640px){{.columns{{grid-template-columns:1fr}}}}
</style></head><body><main><header><div class="brand">COVERAGE DESK / R24C</div><nav><a href="/snapshot.json">JSON evidence snapshot</a></nav></header>
<h1>What needs a second look?</h1><p class="subtitle">One-device, zero-service, read-only demonstration · synthetic records only</p>
<div class="warning" role="status"><strong>{v(e["verdict"])}</strong><div>{len(e["source_gaps"])} source gaps · {len(e["unresolved"])} unresolved anomalies. This prototype cannot access any LMS.</div></div>
<div class="metrics"><section><strong>{d["courses"]}</strong><small>synthetic enrolled courses</small></section>
<section><strong>{e["formal_cards_observed"]}</strong><small>formal cards in fixture</small></section>
<section><strong>{e["displayed_missing"]}</strong><small>displayed Missing; not inferred overdue</small></section></div>
<div class="columns"><section class="panel"><h2>Expected sources</h2><ul>{channels}</ul></section><section><h2>Exceptions with source keys</h2>{evidence}</section></div>
<footer>{v(d["provenance"])}. No collection, no authentication, no AI calls, no automatic submissions.</footer></main></body></html>'''


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        snap = snapshot()
        if self.path == "/":
            body, mime = render(snap).encode(), "text/html; charset=utf-8"
        elif self.path == "/snapshot.json":
            body, mime = json.dumps(snap, indent=2).encode(), "application/json; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cli", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--serve", action="store_true")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    if args.serve:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
        print(f"Synthetic desk at http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
    else:
        s = snapshot()
        if args.json:
            print(json.dumps(s, indent=2))
        else:
            e = s["evaluation"]
            print(f'8 courses | {e["formal_cards_observed"]} cards | {e["displayed_missing"]} displayed Missing')
            print(e["verdict"])
            print("Source gaps:", ", ".join(e["source_gaps"]))
            print("Unresolved:", ", ".join(e["unresolved"]))


if __name__ == "__main__":
    main()

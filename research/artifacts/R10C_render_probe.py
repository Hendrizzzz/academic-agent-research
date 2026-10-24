#!/usr/bin/env python3
"""R10C: reproducible synthetic document-export probe (no LMS content, no network).

Requires: pandoc, LibreOffice, Python packages weasyprint and pymupdf (fitz).
Run: python R10C_render_probe.py --out ./r10c-output

The script verifies detectable invariants, NOT academic style, screen-reader
accessibility, Word/Google Docs parity, or human approval. All citations are fake.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def run(argv, cwd):
    proc = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(f"{argv[0]} exit {proc.returncode}: {proc.stderr[-1200:]}")
    return proc.stdout


def make_fixture(work):
    bib = '''@article{doe2024,
  author = {Doe, Alex}, title = {Evidence and Revision},
  journal = {Example Journal}, year = {2024}, volume = {2}, pages = {11--19}
}
@book{chen2025,
  author = {Chen, Mei}, title = {Accessible Study Documents},
  publisher = {Fictional Press}, year = {2025}
}
'''
    rows = ["| Step | Observation | Source |", "|:--|:--|:--|"]
    for n in range(1, 35):
        rows.append(f"| Row {n:02d} | Synthetic check {n:02d}: repeated long-form text for controlled pagination and cell wrapping. | Test-only source {n:02d} |")
    md = '''---
title: "Synthetic Academic Deliverable"
author: "Research fixture (not a student)"
lang: en
---

# Summary

This is a *synthetic* academic fixture with a long table, citations, and Unicode: García — Δ.
The premise has a citation [@doe2024] and a second source [@chen2025, pp. 3-4].

# Method

This paragraph is a source-independent formatting comparison. The reference list must be present and readable.

Table: Synthetic workload checkpoints.

''' + "\n".join(rows) + '''

# Interpretation

Final sentinel phrase: END OF SYNTHETIC REPORT.

# References
'''
    css = '''@page { size: A4; margin: 22mm 21mm; @bottom-center { content: counter(page); } }
body { font: 11pt/1.5 "DejaVu Serif", serif; color: #202020; }
h1 { font: bold 17pt "DejaVu Sans", sans-serif; page-break-after: avoid; }
h2 { font: bold 13pt "DejaVu Sans", sans-serif; page-break-after: avoid; }
table { width: 100%; border-collapse: collapse; font: 9pt/1.3 "DejaVu Sans", sans-serif; }
th, td { border: 0.5pt solid #666; padding: 4pt; vertical-align: top; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
'''
    (work / "fixture.md").write_text(md, encoding="utf-8")
    (work / "references.bib").write_text(bib, encoding="utf-8")
    (work / "report.css").write_text(css, encoding="utf-8")


def pdf_audit(path, required):
    import fitz
    d = fitz.open(path)
    text = "\n".join(page.get_text(sort=True) for page in d)
    missing = [t for t in required if t not in text]
    out_of_page_spans = 0
    for page in d:
        bound = page.rect
        for block in page.get_text("dict")["blocks"]:
            if "lines" not in block:
                continue
            for line in block["lines"]:
                for span in line["spans"]:
                    x0, y0, x1, y1 = span["bbox"]
                    if x0 < -1 or y0 < -1 or x1 > bound.width + 1 or y1 > bound.height + 1:
                        out_of_page_spans += 1
    first = d[0]
    pix = first.get_pixmap(matrix=fitz.Matrix(1.15, 1.15), alpha=False)
    pix.save(str(path.with_suffix(".first.png")))
    data = path.read_bytes()
    return {
        "pages": len(d), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "missing_text_sentinels": missing, "text_spans_outside_media_box": out_of_page_spans,
        "annotations_with_links": sum(len(list(p.get_links())) for p in d),
        "has_StructTreeRoot": bool(d.pdf_catalog() and d.xref_get_key(d.pdf_catalog(), "StructTreeRoot")[0] != "null"),
        "first_page_preview": path.with_suffix(".first.png").name
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="r10c-output")
    args = ap.parse_args()
    output = Path(args.out).resolve()
    output.mkdir(parents=True, exist_ok=True)
    for binary in ["pandoc", "libreoffice"]:
        if not shutil.which(binary):
            raise RuntimeError(f"Missing free dependency: {binary}")
    import fitz  # noqa: F401
    from weasyprint import HTML
    with tempfile.TemporaryDirectory(prefix="r10c-") as tmp:
        work = Path(tmp)
        make_fixture(work)
        pandoc_version = run(["pandoc", "--version"], work).splitlines()[0]
        lo_version = run(["libreoffice", "--version"], work).strip()
        import weasyprint
        run(["pandoc", "fixture.md", "--standalone", "--citeproc", "--bibliography=references.bib", "--to=docx", "--output", str(output / "pandoc.docx")], work)
        run(["pandoc", "fixture.md", "--standalone", "--citeproc", "--bibliography=references.bib", "--to=html5", "--css=report.css", "--output", str(work / "report.html")], work)
        profile = (work / "lo-profile").resolve().as_uri()
        run(["libreoffice", f"-env:UserInstallation={profile}", "--headless", "--convert-to", "pdf:writer_pdf_Export", "--outdir", str(output), str(output / "pandoc.docx")], work)
        (output / "pandoc.pdf").rename(output / "writer.pdf")
        HTML(filename=str(work / "report.html"), base_url=str(work)).write_pdf(str(output / "html.pdf"))
        required = ["Synthetic Academic Deliverable", "García", "Doe", "Chen", "Row 34", "END OF SYNTHETIC REPORT"]
        results = {
            "as_of": "2026-10-25",
            "environment": {"pandoc": pandoc_version, "libreoffice": lo_version, "weasyprint": weasyprint.__version__, "pymupdf": fitz.VersionBind},
            "fixture": "fully synthetic; identical pandoc source + bibliography for both paths; distinct PDF layout engines",
            "paths": {}, "not_tested": ["Google Docs export", "Word rendering", "Zotero live fields", "human visual sign-off", "PDF/UA external conformance", "screen-reader reading order"]
        }
        with zipfile.ZipFile(output / "pandoc.docx") as z:
            xml = ET.fromstring(z.read("word/document.xml"))
            w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            results["paths"]["pandoc_docx"] = {
                "bytes": (output / "pandoc.docx").stat().st_size,
                "headings": sum(1 for e in xml.iter(f"{w}pStyle") if e.attrib.get(f"{w}val", "").startswith("Heading")),
                "tables": len(list(xml.iter(f"{w}tbl"))),
                "has_live_zotero_fields": any("ZOTERO" in z.read(name).decode("utf-8", errors="ignore") for name in z.namelist() if name.endswith(".xml")),
                "structural_check_only": True
            }
        results["paths"]["writer_pdf"] = pdf_audit(output / "writer.pdf", required)
        results["paths"]["html_pdf"] = pdf_audit(output / "html.pdf", required)
        results["pass_basic_text"] = all(not results["paths"][k]["missing_text_sentinels"] for k in ["writer_pdf", "html_pdf"])
        (output / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(results, indent=2, ensure_ascii=False))
        if not results["pass_basic_text"]:
            raise SystemExit("FAIL: PDF missing text sentinel")


if __name__ == "__main__":
    main()

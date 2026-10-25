#!/usr/bin/env python3
"""
R34A synthetic DOCX handoff probe.

Purpose:
- model a recurring FRIP monthly-progress DOCX with header + table fields;
- inject a tracked/revision-marked paragraph at OOXML level;
- verify that python-docx 1.2.x does not expose that paragraph through
  Document.paragraphs;
- perform a narrow table-cell update rather than whole-paragraph replacement;
- verify the tracked XML, header, and package parts survive;
- smoke-test final rendering through LibreOffice headless PDF conversion.

This is a synthetic capability test, not a test against the student's real report.
Requires: python-docx, lxml, LibreOffice/soffice.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from lxml import etree

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}


def read_zip(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path, "r") as zf:
        return {name: zf.read(name) for name in zf.namelist()}


def write_zip(path: Path, parts: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in parts.items():
            zf.writestr(name, data)


def build_fixture(path: Path) -> None:
    doc = Document()
    header = doc.sections[0].header.paragraphs[0]
    header.text = "FRIP MONTHLY PROGRESS REPORT"
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("Monthly Progress Report", level=1)
    doc.add_paragraph("Stable narrative paragraph.")

    table = doc.add_table(rows=4, cols=2)
    table.style = "Table Grid"
    values = [
        ("Month", "September 2026"),
        ("Progress", "Completed literature synthesis and advisor consultation."),
        ("Blockers", "Awaiting advisor feedback."),
        ("Next month", "Revise methodology and prepare October report."),
    ]
    for row, (key, value) in enumerate(values):
        table.cell(row, 0).text = key
        table.cell(row, 1).text = value

    doc.add_paragraph("Tracked paragraph placeholder.")
    doc.save(path)


def inject_revision_paragraph(source: Path, destination: Path) -> None:
    parts = read_zip(source)
    root = etree.fromstring(parts["word/document.xml"])

    target = None
    for paragraph in root.xpath(".//w:p", namespaces=NS):
        text = "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))
        if text == "Tracked paragraph placeholder.":
            target = paragraph
            break
    assert target is not None, "fixture paragraph not found"

    parent = target.getparent()
    index = parent.index(target)
    parent.remove(target)

    insertion = etree.Element(f"{{{W_NS}}}ins")
    insertion.set(f"{{{W_NS}}}id", "7")
    insertion.set(f"{{{W_NS}}}author", "Synthetic Reviewer")
    insertion.set(f"{{{W_NS}}}date", "2026-10-25T00:00:00Z")
    insertion.append(target)
    parent.insert(index, insertion)

    parts["word/document.xml"] = etree.tostring(
        root, xml_declaration=True, encoding="UTF-8", standalone="yes"
    )
    write_zip(destination, parts)


def main() -> int:
    office = shutil.which("libreoffice") or shutil.which("soffice")
    if not office:
        raise RuntimeError("LibreOffice/soffice not found")

    with tempfile.TemporaryDirectory(prefix="r34a_docx_probe_") as tmp:
        tmpdir = Path(tmp)
        baseline = tmpdir / "baseline.docx"
        reviewed = tmpdir / "reviewed.docx"
        updated = tmpdir / "updated.docx"
        pdf_dir = tmpdir / "pdf"
        pdf_dir.mkdir()

        build_fixture(baseline)
        inject_revision_paragraph(baseline, reviewed)

        doc = Document(reviewed)
        visible = [p.text for p in doc.paragraphs]
        tracked_visible = any(
            "Tracked paragraph placeholder." in text for text in visible
        )
        assert tracked_visible is False
        assert len(doc.tables) == 1

        doc.tables[0].cell(0, 1).text = "October 2026"
        doc.tables[0].cell(1, 1).text = (
            "Completed revised literature synthesis; logged advisor "
            "consultation and decisions."
        )
        doc.save(updated)

        before = read_zip(reviewed)
        after = read_zip(updated)
        after_xml = after["word/document.xml"].decode("utf-8")

        checks = {
            "tracked_paragraph_hidden_from_high_level_model": tracked_visible is False,
            "tracked_revision_preserved_after_targeted_edit": (
                "w:ins" in after_xml
                and "Tracked paragraph placeholder." in after_xml
            ),
            "header_preserved": (
                b"FRIP MONTHLY PROGRESS REPORT" in after["word/header1.xml"]
            ),
            "package_parts_unchanged": set(before) == set(after),
        }

        reopened = Document(updated)
        checks["month_updated"] = (
            reopened.tables[0].cell(0, 1).text == "October 2026"
        )
        checks["progress_updated"] = (
            "logged advisor consultation" in reopened.tables[0].cell(1, 1).text
        )

        render = subprocess.run(
            [
                office,
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(pdf_dir),
                str(updated),
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        pdf = pdf_dir / "updated.pdf"
        checks["libreoffice_pdf_render_ok"] = (
            render.returncode == 0 and pdf.exists() and pdf.stat().st_size > 0
        )

        assert all(checks.values()), checks

        result = {
            "status": "PASS",
            "python": sys.version.split()[0],
            "python_docx": __import__("docx").__version__,
            "libreoffice": subprocess.run(
                [office, "--version"],
                capture_output=True,
                text=True,
                check=False,
            ).stdout.strip(),
            "checks": checks,
            "scope": "synthetic fixture only; no real student report opened or modified",
        }
        print(json.dumps(result, indent=2))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

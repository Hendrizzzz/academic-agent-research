#!/usr/bin/env python3
"""Reproducible R14A probe for code-native academic diagrams.

Requires Graphviz `dot` on PATH. It tests four properties that a student-facing
visual pipeline can verify without judging bitmap aesthetics:
1. a declared graph renders successfully to SVG;
2. all expected text labels survive into the SVG;
3. two same-input renders are byte-identical on this runtime;
4. malformed DOT fails closed with a non-zero exit code.

This is a local reproducibility probe, not a claim of cross-version or
cross-platform byte identity.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET

DOT = r'''digraph AcademicVisualGate {
  rankdir=LR;
  graph [labelloc="t", label="Academic visual production gate"];
  node [shape=box];
  req [label="Teacher requirement"];
  source [label="Source/license ledger"];
  edit [label="Editable diagram source"];
  render [label="SVG/PDF render"];
  qa [label="Label + edge QA"];
  approval [label="Student approval"];
  deliver [label="Deliverable"];
  req -> source -> edit -> render -> qa -> approval -> deliver;
}
'''

EXPECTED_TEXT = [
    "Academic visual production gate",
    "Teacher requirement",
    "Source/license ledger",
    "Editable diagram source",
    "SVG/PDF render",
    "Label + edge QA",
    "Student approval",
    "Deliverable",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render(dot: str, out: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["dot", "-Tsvg", "-o", str(out)],
        input=dot,
        text=True,
        capture_output=True,
        check=False,
    )


def main() -> int:
    if not shutil.which("dot"):
        print(json.dumps({"ok": False, "error": "Graphviz 'dot' not found on PATH"}, indent=2))
        return 2

    version = subprocess.run(["dot", "-V"], text=True, capture_output=True, check=False)
    version_text = (version.stderr or version.stdout).strip()

    with tempfile.TemporaryDirectory(prefix="r14a-") as td:
        td = Path(td)
        a, b = td / "a.svg", td / "b.svg"
        ra, rb = render(DOT, a), render(DOT, b)
        if ra.returncode or rb.returncode:
            print(json.dumps({"ok": False, "render_a": ra.stderr, "render_b": rb.stderr}, indent=2))
            return 1

        root = ET.fromstring(a.read_text(encoding="utf-8"))
        texts = ["".join(el.itertext()) for el in root.iter() if el.tag.endswith("text")]
        labels_present = {label: label in texts for label in EXPECTED_TEXT}

        bad = subprocess.run(
            ["dot", "-Tsvg"],
            input="digraph { A -> }\n",
            text=True,
            capture_output=True,
            check=False,
        )

        result = {
            "ok": all(labels_present.values()) and sha256(a) == sha256(b) and bad.returncode != 0,
            "graphviz_version": version_text,
            "svg_bytes": a.stat().st_size,
            "sha256_a": sha256(a),
            "sha256_b": sha256(b),
            "same_input_byte_identical_on_this_runtime": sha256(a) == sha256(b),
            "expected_text_present": labels_present,
            "malformed_dot_exit_code": bad.returncode,
            "malformed_dot_error": bad.stderr.strip(),
            "scope_note": "Byte identity was tested only on this runtime/version; structural correctness beyond declared labels/edges needs task-specific checks.",
        }
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

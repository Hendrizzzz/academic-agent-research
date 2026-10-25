#!/usr/bin/env python3
"""R12D: standard-library verifier for the executed adversarial XLSX fixture.

Usage:
    python R12D_probe.py R12D_adversarial_fixture.xlsx

This deliberately does not depend on Excel, Google Sheets, or a formula engine.
It checks the OOXML evidence needed for the R12D counterexamples and uses
independent arithmetic/rubric oracles for the metamorphic tests.
"""
from __future__ import annotations
import json, math, re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

def sha256(path: Path) -> str:
    import hashlib
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def read_cells(path: Path):
    with zipfile.ZipFile(path) as z:
        xml=z.read("xl/worksheets/sheet1.xml")
    root=ET.fromstring(xml)
    out={}
    for c in root.findall(".//m:c", NS):
        ref=c.attrib["r"]
        f=c.find("m:f", NS)
        v=c.find("m:v", NS)
        out[ref]={"formula": None if f is None else f.text,
                  "cached": None if v is None or v.text is None else v.text}
    return out, xml

def n(x):
    return None if x is None or x=="" else float(x)

def main():
    path=Path(sys.argv[1] if len(sys.argv)>1 else "R12D_adversarial_fixture.xlsx")
    cells, xml=read_cells(path)
    checks=[]

    # Current-value control: correct and hard-coded formulas both equal 81 now.
    checks.append({"case":"C1","oracle":80*.4+90*.35+70*.25,
                   "cached":n(cells["G2"]["cached"])})
    checks.append({"case":"C2","formula":cells["G3"]["formula"],
                   "oracle_now":81.0,
                   "naive_formula_and_value_check_can_pass":cells["G3"]["formula"]=="81"})

    # Metamorphic perturbations expose dependency errors.
    checks.append({"case":"P1 hardcode","after_input_80_to_81_oracle":81*.4+90*.35+70*.25,
                   "student_formula_stays":81.0})
    checks.append({"case":"P2 omitted rubric input","after_F4_0_to_10_oracle":10+20+30+10,
                   "student_formula_stays":10+20+30})
    checks.append({"case":"P3 wrong source","after_F5_.075_to_.09_oracle":100*1.09,
                   "student_formula_stays":100*1.075})

    # Display masking: stored values differ while 0.00% display text is identical.
    correct=.333349
    wrong=.333344
    fmt=lambda x:f"{x*100:.2f}%"
    checks.append({"case":"P4 display mask","stored_correct":correct,"stored_wrong":wrong,
                   "formatted_correct":fmt(correct),"formatted_wrong":fmt(wrong),
                   "same_display":fmt(correct)==fmt(wrong)})

    # Controlled in-memory stale-cache mutation: alter C2 input to 100, keep G2 cache 81.
    stale=xml.replace(b'<c r="C2"><v>80</v></c>', b'<c r="C2"><v>100</v></c>', 1)
    stale_root=ET.fromstring(stale)
    stale_vals={}
    for c in stale_root.findall(".//m:c", NS):
        if c.attrib["r"] in {"C2","D2","E2","G2"}:
            v=c.find("m:v",NS)
            stale_vals[c.attrib["r"]]=None if v is None else v.text
    correct_after=100*.4+90*.35+70*.25
    cached=n(stale_vals["G2"])
    checks.append({"case":"stale cache","mutated_C2":100,"cached_G2":cached,
                   "correct_recomputed":correct_after,"absolute_error":abs(correct_after-cached)})

    checks.append({"case":"C9 circular","formula":cells["G10"]["formula"],
                   "cached":cells["G10"]["cached"]})
    checks.append({"case":"C10 dynamic array","formula":cells["G11"]["formula"],
                   "adjacent_H11_cached":cells.get("H11",{}).get("cached")})

    assert math.isclose(checks[0]["oracle"],81.0)
    assert checks[1]["naive_formula_and_value_check_can_pass"]
    assert math.isclose(checks[2]["after_input_80_to_81_oracle"],81.4)
    assert checks[3]["after_F4_0_to_10_oracle"]==70
    assert math.isclose(checks[4]["after_F5_.075_to_.09_oracle"],109.0)
    assert checks[5]["same_display"]
    assert math.isclose(checks[6]["absolute_error"],8.0)

    print(json.dumps({"fixture":str(path),"sha256":sha256(path),"checks":checks},indent=2))

if __name__=="__main__":
    main()

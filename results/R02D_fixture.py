"""Synthetic R02D probe: Python 3, no account/network access."""
ROWS=[("F01","work","A"),("S01","stream","A"),("C01","comment","A"),
("M01","pdf","A"),("S02","stream","A"),("C02","comment","N"),
("S03","stream","N"),("C03","comment","N"),("C04","comment","N"),
("F02","work","A"),("F03","work","A"),("S04","stream","A"),
("S05","stream","N"),("S06","stream","N"),("F04","work","A"),("S07","stream","?")]
TRUTH={i for i,c,t in ROWS if t=="A"}
CHANNELS={"classwork":{"work"},"api_plus_files":{"work","stream","pdf"},
          "loaded_browser":{"work","stream","comment","pdf"}}
def probe(mode,blocked=(),failed=()):
    seen={i for i,c,t in ROWS if c in CHANNELS[mode] and i not in blocked}
    uncovered={"work","stream","comment","pdf"}-CHANNELS[mode]
    return len(seen & TRUTH),len(TRUTH-seen),not (uncovered or blocked or failed)
assert len(ROWS)==16 and len(TRUTH)==9
assert probe("classwork")==(4,5,False)
assert probe("api_plus_files")==(8,1,False)
assert probe("loaded_browser")==(9,0,True)
assert probe("loaded_browser",blocked=("M01",),failed=("comment/page2",))==(8,1,False)
def changes(before,after): return [k for k,v in after.items() if before.get(k)!=v]
assert changes({"S01":"h1"},{"S01":"h1"})==[]
assert changes({"S01":"h1"},{"S01":"h2"})==["S01"]
print("R02D PASS: 16 fictional records; 9 actionable; 4/9, 8/9, 9/9, 8/9; faults prevent all-clear")

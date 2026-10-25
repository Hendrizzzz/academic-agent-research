#!/usr/bin/env python3
"""R40D synthetic task-identity probe. Stdlib only."""
import csv, json, re, sys
from datetime import date
from difflib import SequenceMatcher

STOP={"the","a","an","to","for","of","and","your","please","submit","assignment","activity"}
ORDINAL_RE=re.compile(r"#?\\b(\\d+)\\b")

def norm(s):
    return [t for t in re.sub(r"[^a-z0-9]+"," ",s.lower()).split() if t not in STOP]

def jacc(a,b):
    A,B=set(norm(a)),set(norm(b))
    return len(A&B)/len(A|B) if A|B else 0.0

def sim(a,b):
    x,y=" ".join(norm(a))," ".join(norm(b))
    return max(jacc(a,b),SequenceMatcher(None,x,y).ratio())

def days(a,b):
    if not a or not b: return None
    return abs((date.fromisoformat(a)-date.fromisoformat(b)).days)

def exact(row):
    return row["left_course"]==row["right_course"] and norm(row["left_title"])==norm(row["right_title"])

def fuzzy(row):
    if row["left_course"]!=row["right_course"]: return False
    dd=days(row["left_due"],row["right_due"])
    return sim(row["left_title"],row["right_title"])>=0.58 and (dd is None or dd<=14)

def evidence(row):
    if row["left_course"]!=row["right_course"]: return False
    if row["left_kind"]=="milestone" or row["right_kind"]=="milestone": return False
    la,ra=row["left_anchor"],row["right_anchor"]
    lr=set(filter(None,row["left_refs"].split(";")))
    rr=set(filter(None,row["right_refs"].split(";")))
    if la and ra and la==ra: return True
    if la and la in rr: return True
    if ra and ra in lr: return True
    support={"external","update","material","submission","status"}
    if lr & rr and ((row["left_kind"] in support) ^ (row["right_kind"] in support)): return True
    na=set(ORDINAL_RE.findall(row["left_title"]))
    nb=set(ORDINAL_RE.findall(row["right_title"]))
    if na and nb and na!=nb: return False
    if la and ra and la!=ra: return False
    dd=days(row["left_due"],row["right_due"])
    if sim(row["left_title"],row["right_title"])>=0.72 and (dd is None or dd<=3): return None
    return False

def score(rows, fn):
    tp=fp=tn=fnn=up=un=0
    errors=[]
    for r in rows:
        gold=r["gold_same_root"].lower()=="true"
        p=fn(r)
        if p is None:
            if gold: up+=1
            else: un+=1
        elif p and gold: tp+=1
        elif p and not gold: fp+=1; errors.append(r["case"])
        elif not p and gold: fnn+=1; errors.append(r["case"])
        else: tn+=1
    return {"tp":tp,"fp":fp,"tn":tn,"fn":fnn,"unknown_positive":up,"unknown_negative":un,
            "precision":round(tp/(tp+fp),3) if tp+fp else 0,
            "recall":round(tp/(tp+fnn+up),3) if tp+fnn+up else 0,
            "errors":errors}

path=sys.argv[1] if len(sys.argv)>1 else "R40D_identity_fixture.csv"
with open(path,encoding="utf-8-sig",newline="") as f:
    rows=list(csv.DictReader(f))

out={"fixture":path,"cases":len(rows),"strategies":{
    "exact_title_course":score(rows,exact),
    "fuzzy_title_date":score(rows,fuzzy),
    "evidence_gated_graph":score(rows,evidence)}}
print(json.dumps(out,indent=2,ensure_ascii=False))

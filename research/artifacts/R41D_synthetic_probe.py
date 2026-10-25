#!/usr/bin/env python3
"""R41D synthetic, read-only decision fixture. Python 3.9+. No network/accounts."""
import json, re
from collections import Counter

# Synthetic and anonymized; independent of real course text, names, URLs and grades.
CASES = [
 ("F01","coursework","Submit analysis worksheet by Friday","2026-10-30","assigned",False,True,False,"task"),
 ("F02","coursework","Lab report due next week","2026-11-02","assigned",False,True,False,"task"),
 ("F03","announcement","Please write and submit a one-page position paper by Friday",None,"",False,True,False,"task"),
 ("F04","pdf","Stage 2: upload the prototype specification November 8",None,"",False,True,False,"task"),
 ("F05","comment","Resubmit the corrected outline at our next class",None,"",False,True,False,"task"),
 ("F06","announcement","Well done on the completed showcase!",None,"",False,True,False,"no"),
 ("F07","announcement","You may submit an optional practice essay",None,"",False,True,False,"no"),
 ("F08","coursework","Submit last year's worksheet","2025-01-14","missing",True,True,False,"no"),
 ("F09","coursework","Team presentation file uploaded by member; check own acknowledgement","2026-10-29","assigned",False,True,False,"task"),
 ("F10","coursework","Essay is returned and graded; To-do still says missing","2026-10-20","returned",False,True,True,"review"),
 ("F11","pdf","PDF attachment could not be opened",None,"",False,False,False,"review"),
 ("F12","coursework","Weekly report due soon; email search is empty","2026-10-27","assigned",False,True,False,"task"),
 ("F13","material","For background, review the textbook chapter",None,"",False,True,False,"no"),
 ("F14","form","Submit the fieldwork report through the external form",None,"",False,True,False,"task"),
 ("F15","coursework","Handwrite your personal reflection; AI writing forbidden","2026-10-31","assigned",False,True,False,"task"),
 ("F16","announcement","The updated rubric is now attached; consult it before revising",None,"",False,True,False,"review"),
 ("F17","announcement","Please bring your signed paper record to the meeting",None,"",False,True,False,"task"),
 ("F18","comment","Please read this comment, no further submission needed",None,"",False,True,False,"no"),
]
KEYS=("id","channel","text","due","state","archived","accessible","status_conflict","gold")
rows=[dict(zip(KEYS,c)) for c in CASES]
assert len(rows)==len({r["id"] for r in rows})

ACTION=re.compile(r"\b(submit|upload|resubmit|handwrite|bring|write|corrected)\b",re.I)
def decide(r, mode):
    if r["archived"]: return "no"
    if mode=="cards":
        return "task" if (r["channel"]=="coursework" and r["due"] and r["state"] not in ("turned_in","returned")) else "no"
    if mode=="feeds":
        if r["channel"] not in {"coursework","announcement","comment"}: return "no"
        return "task" if (r["due"] or ACTION.search(r["text"])) else "no"
    if mode=="ledger":
        if not r["accessible"] or r["status_conflict"]: return "review"
        if "rubric" in r["text"].lower() and "updated" in r["text"].lower(): return "review"
        if "optional" in r["text"].lower() or "no further submission" in r["text"].lower(): return "no"
        if r["channel"] in {"coursework","announcement","comment","pdf","form","material"}:
            return "task" if (r["due"] or ACTION.search(r["text"])) else "no"
        return "no"
    raise ValueError(mode)

def evaluate(mode):
    out=[(r["id"], r["gold"], decide(r,mode)) for r in rows]
    tp=sum(g=="task" and p=="task" for _,g,p in out)
    fp=sum(g!="task" and p=="task" for _,g,p in out)
    fn=sum(g=="task" and p!="task" for _,g,p in out)
    review_hit=sum(g=="review" and p=="review" for _,g,p in out)
    review_miss=sum(g=="review" and p=="no" for _,g,p in out)
    return {"mode":mode,"task_tp":tp,"task_fp":fp,"task_fn":fn,
            "task_precision":round(tp/(tp+fp),3) if tp+fp else None,
            "task_recall":round(tp/(tp+fn),3),
            "review_hit":review_hit,"review_miss":review_miss,
            "errors":[{"id":i,"expected":g,"actual":p} for i,g,p in out if g!=p]}
if __name__=="__main__":
    print(json.dumps({"date":"2026-10-25","setting":"synthetic offline",
          "cases":len(rows),"gold_counts":dict(Counter(x["gold"] for x in rows)),
          "results":[evaluate(x) for x in ("cards","feeds","ledger")]},
          indent=2))

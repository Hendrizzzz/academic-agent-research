"""R22E: synthetic, read-only provenance/receipt gate.
No LMS calls or model inference; these tests validate a policy, not its field accuracy.
Run: python R22E_proof_gate.py
"""
from dataclasses import dataclass, replace
from hashlib import sha256
import json

@dataclass(frozen=True)
class Case:
    name: str
    source_seen: bool = True
    stream_seen: bool = True
    attachments_seen: bool = True
    rubric_source_digest: str = "rubric-v2"
    artifact_reviewed_against: str = "rubric-v2"
    local_bytes: bytes = b"student work sample"
    local_digest_at_review: str = sha256(b"student work sample").hexdigest()
    intended_course: str = "C1"
    intended_task: str = "A1"
    intended_owner: str = "S1"
    remote_course: str = "C1"
    remote_task: str = "A1"
    remote_owner: str = "S1"
    remote_state: str = "TURNED_IN"
    remote_readback: bool = True
    remote_attachment_digest: str | None = sha256(b"student work sample").hexdigest()
    status_conflict: bool = False
    human_required: bool = False


def gate(c: Case) -> dict:
    reasons=[]
    if not c.source_seen: reasons.append("TASK_NOT_OBSERVED")
    if not c.stream_seen: reasons.append("STREAM_NOT_SCANNED")
    if not c.attachments_seen: reasons.append("ATTACHMENTS_NOT_READ")
    if c.rubric_source_digest != c.artifact_reviewed_against: reasons.append("RUBRIC_DRIFT")
    local_hash = sha256(c.local_bytes).hexdigest()
    if local_hash != c.local_digest_at_review: reasons.append("ARTIFACT_DRIFT")
    if c.human_required: reasons.append("HUMAN_EVIDENCE_REQUIRED")
    if (c.remote_course,c.remote_task,c.remote_owner)!=(c.intended_course,c.intended_task,c.intended_owner):
        reasons.append("TARGET_OR_OWNER_MISMATCH")
    if not c.remote_readback or c.remote_state != "TURNED_IN":
        reasons.append("NO_REMOTE_SUBMISSION_ACK")
    if c.status_conflict: reasons.append("STATUS_CONFLICT")
    if c.remote_attachment_digest is not None and c.remote_attachment_digest != local_hash:
        reasons.append("REMOTE_FILE_MISMATCH")
    if reasons:
        return {"state":"HOLD", "reasons":reasons}
    if c.remote_attachment_digest is None:
        return {"state":"ACKNOWLEDGED_CONTENT_UNVERIFIED", "reasons":["REMOTE_BYTES_UNKNOWN"]}
    return {"state":"CONTENT_AND_DELIVERY_CHECKED", "reasons":[]}


def weak_label_only(c: Case) -> str:
    # deliberately bad comparator: a valid-looking LMS status, with no provenance match
    return "DONE" if c.remote_state=="TURNED_IN" else "NOT_DONE"

BASE=Case("All synthetic receipts match")
CASES=[
  (BASE,"CONTENT_AND_DELIVERY_CHECKED"),
  (replace(BASE,name="Missing stream scan",stream_seen=False),"HOLD"),
  (replace(BASE,name="PDF unreachable",attachments_seen=False),"HOLD"),
  (replace(BASE,name="Stream-only task missed",source_seen=False),"HOLD"),
  (replace(BASE,name="Teacher changed rubric",rubric_source_digest="rubric-v3"),"HOLD"),
  (replace(BASE,name="Artifact edited after review",local_bytes=b"changed work"),"HOLD"),
  (replace(BASE,name="Wrong task receipt",remote_task="A2"),"HOLD"),
  (replace(BASE,name="Wrong course receipt",remote_course="C2"),"HOLD"),
  (replace(BASE,name="Teammate upload",remote_owner="S2"),"HOLD"),
  (replace(BASE,name="Upload not turned in",remote_state="UPLOADED"),"HOLD"),
  (replace(BASE,name="Contradictory status",status_conflict=True),"HOLD"),
  (replace(BASE,name="Readback inaccessible",remote_readback=False),"HOLD"),
  (replace(BASE,name="External form receipt absent",remote_state="UNKNOWN"),"HOLD"),
  (replace(BASE,name="Human participation needed",human_required=True),"HOLD"),
  (replace(BASE,name="Wrong uploaded file",remote_attachment_digest=sha256(b"different upload").hexdigest()),"HOLD"),
  (replace(BASE,name="LMS confirms submit but not bytes",remote_attachment_digest=None),"ACKNOWLEDGED_CONTENT_UNVERIFIED"),
]

def run():
    checks=[]
    for c, expected in CASES:
        result=gate(c)
        assert result["state"]==expected,(c.name,result,expected)
        checks.append({"case":c.name,"expected":expected,"observed":result["state"],
                       "reasons":result["reasons"],"naive":weak_label_only(c)})
    summary={"synthetic_cases":len(checks),"assertions_passed":len(checks),
             "fully_checked":sum(x["observed"]=="CONTENT_AND_DELIVERY_CHECKED" for x in checks),
             "ack_only":sum(x["observed"]=="ACKNOWLEDGED_CONTENT_UNVERIFIED" for x in checks),
             "held":sum(x["observed"]=="HOLD" for x in checks),
             "naive_done_on_nonfullychecked":sum(x["naive"]=="DONE" and x["observed"]!="CONTENT_AND_DELIVERY_CHECKED" for x in checks)}
    print(json.dumps({"summary":summary,"cases":checks},indent=2))
    return summary

if __name__=="__main__": run()

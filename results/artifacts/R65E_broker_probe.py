from dataclasses import dataclass
from typing import Literal
import hashlib, json

State = Literal["assigned","missing","turned_in","graded","unknown"]
Decision = Literal[
    "OPEN","COMPLETE","DISCOVERED_UNTRACKED","NEEDS_RECONCILE",
    "NEEDS_MEMBER_RECEIPT","REJECT_WORKER_RESULT"
]

@dataclass(frozen=True)
class Observation:
    source: str
    state: State
    authoritative: bool
    subject: str = "student"
    payload: str = ""

    @property
    def digest(self) -> str:
        return hashlib.sha256(
            json.dumps({
                "source": self.source,
                "state": self.state,
                "authoritative": self.authoritative,
                "subject": self.subject,
                "payload": self.payload,
            }, sort_keys=True).encode()
        ).hexdigest()

@dataclass(frozen=True)
class WorkerReceipt:
    evidence_digests: tuple[str, ...]
    claimed_decision: str

def broker_decide(kind: str, observations: list[Observation],
                  worker_receipt: WorkerReceipt | None = None) -> Decision:
    """Resolve academic state outside the LLM/harness."""
    current = {o.digest for o in observations}
    if worker_receipt and not set(worker_receipt.evidence_digests).issubset(current):
        return "REJECT_WORKER_RESULT"

    auth = [o for o in observations if o.authoritative]

    if any(o.state in ("turned_in","graded") and o.subject == "group" for o in auth):
        if not any(o.state in ("turned_in","graded") and o.subject == "student" for o in auth):
            return "NEEDS_MEMBER_RECEIPT"

    auth_states = {o.state for o in auth if o.state != "unknown"}
    if ("missing" in auth_states or "assigned" in auth_states) and \
       ("turned_in" in auth_states or "graded" in auth_states):
        return "NEEDS_RECONCILE"

    if any(o.state in ("turned_in","graded") and o.subject == "student" for o in auth):
        return "COMPLETE"

    if kind in ("stream_only", "pdf_milestone"):
        return "DISCOVERED_UNTRACKED"

    return "OPEN"

def run_probe() -> list[dict]:
    cases = []

    missing = Observation("classwork-card","missing",True,payload="formal task A")
    cases.append(("formal missing", "formal", [missing], None, "OPEN"))

    stream = Observation("stream-post","assigned",False,subject="none",payload="essay due Oct 30")
    cases.append(("stream-only task", "stream_only", [stream], None, "DISCOVERED_UNTRACKED"))

    pdf = Observation("linked-pdf","assigned",False,subject="none",payload="future milestone")
    cases.append(("PDF milestone", "pdf_milestone", [pdf], None, "DISCOVERED_UNTRACKED"))

    todo = Observation("todo-view","missing",True,payload="exam X")
    detail = Observation("assignment-detail","turned_in",True,payload="exam X")
    cases.append(("conflicting LMS states", "formal", [todo,detail], None, "NEEDS_RECONCILE"))

    group = Observation("submission-panel","turned_in",True,subject="group",payload="shared PDF")
    cases.append(("group upload without member receipt", "formal", [group], None, "NEEDS_MEMBER_RECEIPT"))

    personal = Observation("submission-panel","turned_in",True,subject="student",payload="student-bound receipt")
    cases.append(("student-bound receipt", "formal", [personal], None, "COMPLETE"))

    old = Observation("classwork-card","assigned",True,payload="old version")
    now = Observation("classwork-card","assigned",True,payload="teacher update")
    stale_receipt = WorkerReceipt((old.digest,), "COMPLETE")
    cases.append(("stale worker evidence", "formal", [now], stale_receipt, "REJECT_WORKER_RESULT"))

    results = []
    for name, kind, obs, receipt, expected in cases:
        actual = broker_decide(kind, obs, receipt)
        results.append({"case": name, "expected": expected, "actual": actual, "pass": actual == expected})
    return results

@dataclass(frozen=True)
class Harness:
    name: str
    available: bool
    zero_new_spend: bool
    private_coursework_ok: bool
    priority: int

def choose_harness(private_coursework: bool, harnesses: list[Harness]) -> str | None:
    eligible = [
        h for h in harnesses
        if h.available and h.zero_new_spend and (h.private_coursework_ok or not private_coursework)
    ]
    return min(eligible, key=lambda h: h.priority).name if eligible else None

def run_router_probe() -> list[dict]:
    codex = Harness("codex-chatgpt", True, True, True, 1)
    opencode_chatgpt = Harness("opencode-chatgpt", True, True, True, 2)
    opencode_free = Harness("opencode-free", True, True, False, 3)
    claude_unsubscribed = Harness("claude-code", False, False, True, 4)

    cases = [
        ("private prefers native Codex", True,
         [codex, opencode_chatgpt, opencode_free, claude_unsubscribed], "codex-chatgpt"),
        ("private falls back to OpenCode ChatGPT", True,
         [Harness("codex-chatgpt", False, True, True, 1), opencode_chatgpt, opencode_free], "opencode-chatgpt"),
        ("public/deidentified can use free model", False,
         [Harness("codex-chatgpt", False, True, True, 1),
          Harness("opencode-chatgpt", False, True, True, 2), opencode_free], "opencode-free"),
        ("private refuses free-only route", True,
         [opencode_free, claude_unsubscribed], None),
    ]
    out = []
    for name, private, hs, expected in cases:
        actual = choose_harness(private, hs)
        out.append({"case": name, "expected": expected, "actual": actual, "pass": actual == expected})
    return out

if __name__ == "__main__":
    results = run_probe() + run_router_probe()
    print(json.dumps(results, indent=2))
    passed = sum(r["pass"] for r in results)
    print(f"PASS {passed}/{len(results)}")
    raise SystemExit(0 if passed == len(results) else 1)

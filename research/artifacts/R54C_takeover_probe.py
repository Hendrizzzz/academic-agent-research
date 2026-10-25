#!/usr/bin/env python3
"""R54C synthetic takeover-lease probe. Run: python R54C_takeover_probe.py"""
from dataclasses import dataclass, field
from hashlib import sha256

class StaleRevision(RuntimeError): pass
class LeaseViolation(RuntimeError): pass

@dataclass(frozen=True)
class Event:
    seq:int; actor:str; kind:str; base_revision:int; result_revision:int; detail:str

@dataclass
class Doc:
    text:str
    revision:int=1
    events:list[Event]=field(default_factory=list)
    def edit(self, actor, new_text, required_revision, kind="edit"):
        if required_revision != self.revision:
            raise StaleRevision(f"required revision {required_revision}; current {self.revision}")
        base=self.revision
        self.text=new_text
        self.revision += 1
        self.events.append(Event(len(self.events)+1, actor, kind, base, self.revision,
                                 sha256(new_text.encode()).hexdigest()[:12]))

@dataclass
class TakeoverLease:
    owner:str="AI"
    epoch:int=1
    bound_revision:int=1
    source_digest:str=""
    def take_over(self, doc):
        self.owner="HUMAN"; self.epoch+=1; self.bound_revision=doc.revision
    def hand_back(self, doc, source_digest):
        self.owner="AI"; self.epoch+=1; self.bound_revision=doc.revision; self.source_digest=source_digest
    def assert_ai_can_write(self, doc, source_digest):
        if self.owner!="AI": raise LeaseViolation("AI is paused while the human owns the lease")
        if doc.revision!=self.bound_revision:
            raise StaleRevision(f"lease bound to {self.bound_revision}; current {doc.revision}")
        if self.source_digest and self.source_digest!=source_digest:
            raise LeaseViolation("source evidence changed; re-check before continuing")

def ai_suggest(doc, lease, new_text, source_digest):
    lease.assert_ai_can_write(doc, source_digest)
    doc.edit("AI", new_text, lease.bound_revision, "suggestion")
    lease.bound_revision=doc.revision

def human_edit(doc, lease, new_text):
    if lease.owner!="HUMAN": raise LeaseViolation("human direct-edit path requires takeover first")
    doc.edit("HUMAN", new_text, doc.revision, "direct-edit")
    lease.bound_revision=doc.revision

def test_stale_ai_rejected_after_human_takeover():
    d=Doc("Draft A"); l=TakeoverLease(bound_revision=d.revision, source_digest="src-v1")
    ai_suggest(d,l,"Draft A + AI suggestion","src-v1"); l.take_over(d); human_edit(d,l,"Draft A + student rewrite")
    try: ai_suggest(d,l,"stale AI overwrite","src-v1")
    except LeaseViolation: return
    raise AssertionError

def test_handback_rebinds_to_latest_human_revision():
    d=Doc("Base"); l=TakeoverLease(bound_revision=d.revision, source_digest="src-v1")
    l.take_over(d); human_edit(d,l,"Base + human"); r=d.revision; l.hand_back(d,"src-v1")
    assert l.bound_revision==r
    ai_suggest(d,l,"Base + human + AI proposal","src-v1")
    assert d.events[-1].base_revision==r

def test_source_change_blocks_resume():
    d=Doc("Base"); l=TakeoverLease(bound_revision=d.revision, source_digest="rubric-v1")
    try: ai_suggest(d,l,"AI based on old rubric","rubric-v2")
    except LeaseViolation: return
    raise AssertionError

def test_revision_guard_rejects_out_of_band_edit():
    d=Doc("Base"); l=TakeoverLease(bound_revision=d.revision, source_digest="src-v1")
    d.edit("COLLABORATOR","Base + collaborator",d.revision)
    try: ai_suggest(d,l,"silent overwrite","src-v1")
    except StaleRevision: return
    raise AssertionError

if __name__=="__main__":
    tests=[test_stale_ai_rejected_after_human_takeover,test_handback_rebinds_to_latest_human_revision,
           test_source_change_blocks_resume,test_revision_guard_rejects_out_of_band_edit]
    for t in tests:
        t(); print("PASS",t.__name__)
    print(f"\n{len(tests)}/{len(tests)} takeover invariants passed.")

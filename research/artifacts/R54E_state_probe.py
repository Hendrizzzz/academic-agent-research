from dataclasses import dataclass, field
from hashlib import sha256


def h(s: str) -> str:
    return sha256(s.encode()).hexdigest()[:12]

@dataclass
class Proposal:
    text: str
    base_hash: str
    source_digest: str

@dataclass
class Region:
    rid: str
    text: str
    owner: str = "shared"   # shared | human | agent
    source_digest: str = "src-v1"
    verification: str = "verified"  # verified | stale
    proposal: Proposal | None = None
    log: list[str] = field(default_factory=list)

    def propose_ai(self, text: str):
        self.proposal = Proposal(text, h(self.text), self.source_digest)
        self.log.append("AI proposed change")

    def human_takeover(self, text: str | None = None):
        self.proposal = None
        if text is not None:
            self.text = text
        self.owner = "human"
        self.log.append("Human takeover; pending AI change cancelled")

    def human_edit(self, text: str):
        self.text = text
        self.owner = "human"
        self.proposal = None
        self.log.append("Human edit; pending AI change cancelled")

    def source_update(self, digest: str):
        if digest != self.source_digest:
            self.source_digest = digest
            self.verification = "stale"
            self.log.append("Source changed; verification reopened")

    def resume_ai(self, text: str, delegate: bool = False):
        if self.owner == "human" and not delegate:
            self.log.append("AI resume blocked by human ownership")
            return False
        self.propose_ai(text)
        self.log.append("AI resumed as proposal only")
        return True

    def accept_ai(self):
        if not self.proposal:
            return False, "no proposal"
        if self.proposal.base_hash != h(self.text):
            self.proposal = None
            return False, "base changed"
        if self.proposal.source_digest != self.source_digest:
            self.proposal = None
            return False, "source changed"
        self.text = self.proposal.text
        self.proposal = None
        self.owner = "shared"
        self.verification = "verified"
        self.log.append("Human accepted AI proposal")
        return True, "accepted"


def test_takeover_cancels_and_blocks():
    r = Region("reflection", "Draft reflection")
    r.propose_ai("Polished AI reflection")
    r.human_takeover("My own reflection")
    assert r.proposal is None
    assert r.owner == "human"
    assert not r.resume_ai("Rewrite it")
    assert r.text == "My own reflection"


def test_source_change_reopens_not_overwrites():
    r = Region("claim", "Deadline is Oct 30")
    r.human_takeover()
    r.source_update("src-v2")
    assert r.verification == "stale"
    assert r.owner == "human"
    assert r.text == "Deadline is Oct 30"


def test_human_edit_invalidates_pending_patch():
    r = Region("argument", "A")
    r.propose_ai("B")
    r.human_edit("A plus human nuance")
    ok, why = r.accept_ai()
    assert not ok and why == "no proposal"
    assert r.text == "A plus human nuance"


def test_delegate_means_propose_not_apply():
    r = Region("methods", "Human version", owner="human")
    assert r.resume_ai("AI suggestion", delegate=True)
    assert r.text == "Human version"
    assert r.proposal and r.proposal.text == "AI suggestion"


def test_naive_offset_anchor_fails():
    doc = "Intro\nTarget paragraph\nConclusion"
    start = doc.index("Target")
    end = start + len("Target paragraph")
    shifted = "New heading\n" + doc
    # Reusing raw character offsets after an insertion points at the wrong slice.
    assert shifted[start:end] != "Target paragraph"
    return shifted[start:end]


if __name__ == "__main__":
    tests = [
        test_takeover_cancels_and_blocks,
        test_source_change_reopens_not_overwrites,
        test_human_edit_invalidates_pending_patch,
        test_delegate_means_propose_not_apply,
    ]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    wrong = test_naive_offset_anchor_fails()
    print("PASS test_naive_offset_anchor_fails")
    print(f"FALSIFICATION naive raw-offset anchor now points to: {wrong!r}")
    print("IMPLICATION use stable structural region IDs + content/source digests, not raw offsets, for takeover boundaries")

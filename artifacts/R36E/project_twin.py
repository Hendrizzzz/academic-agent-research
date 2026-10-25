from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

AUTHORITY = {"guide": 1, "announcement": 2, "comment": 3, "formal_card": 4, "submission_detail": 5}

@dataclass
class Evidence:
    source_type: str
    source_id: str
    observed_at: str
    value: str
    authority: int

@dataclass
class Node:
    key: str
    title: str
    due: Optional[str] = None
    due_evidence: List[Evidence] = field(default_factory=list)
    required_gate: Optional[str] = None
    approved_version: Optional[str] = None
    current_version: Optional[str] = None
    status_evidence: List[Evidence] = field(default_factory=list)
    shared_receipts: Set[str] = field(default_factory=set)

    @property
    def blocked(self) -> bool:
        return bool(self.required_gate and self.approved_version != self.current_version)

    @property
    def status(self) -> Optional[str]:
        if not self.status_evidence:
            return None
        return sorted(self.status_evidence, key=lambda e: (e.authority, e.observed_at))[-1].value

    @property
    def conflicts(self) -> List[str]:
        values = {e.value for e in self.status_evidence}
        return sorted(values) if len(values) > 1 else []

class ProjectTwin:
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.changelog: List[str] = []

    def ensure(self, key: str, title: str) -> Node:
        self.nodes.setdefault(key, Node(key=key, title=title))
        return self.nodes[key]

    def ingest_due(self, key, title, due, source_type, source_id, observed_at):
        n = self.ensure(key, title)
        ev = Evidence(source_type, source_id, observed_at, due, AUTHORITY[source_type])
        n.due_evidence.append(ev)
        best = sorted(n.due_evidence, key=lambda e: (e.authority, e.observed_at))[-1]
        if n.due and n.due != best.value:
            self.changelog.append(f"{key}: due {n.due} -> {best.value} via {source_type}")
        n.due = best.value

    def set_version(self, key, version_hash, gate=None):
        n = self.nodes[key]
        n.current_version = version_hash
        if gate:
            n.required_gate = gate

    def approve(self, key, version_hash):
        self.nodes[key].approved_version = version_hash

    def ingest_status(self, key, title, status, source_type, source_id, observed_at):
        n = self.ensure(key, title)
        n.status_evidence.append(Evidence(source_type, source_id, observed_at, status, AUTHORITY[source_type]))

    def receipt(self, key, actor, title=None):
        n = self.ensure(key, title or key.replace("_", " ").title())
        n.shared_receipts.add(actor)

    def snapshot(self):
        return {
            k: {
                "due": n.due,
                "blocked": n.blocked,
                "status": n.status,
                "conflicts": n.conflicts,
                "receipts": sorted(n.shared_receipts),
            }
            for k, n in sorted(self.nodes.items())
        }

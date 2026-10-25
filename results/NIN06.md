---
id: NIN06
status: done
investigated_at: 2026-10-25
---

# NIN06 — Invent project memory beyond chat

## Bottom line

Use **Braided Memory**, not a giant prompt or vector dump. Keep four linked strands: (1) append-only event/provenance ledger, (2) deterministic current-state view, (3) decision/rationale graph, and (4) scoped preference claims. Generate a tiny restart manifest from them; it is a cache, never the source of truth. JSONL/SQLite + Markdown/Git is enough, with no paid service.

A memory atom is typed (`obligation`, `fact`, `preference`, `decision`, `hypothesis`, `artifact`, `action`, `open_loop`) and carries `id`, scope, validity/revisit trigger, confidence, source pointer/hash, and edges such as `supports`, `contradicts`, `depends_on`, `supersedes`. Decision atoms are mini-ADRs: objective/constraint, alternatives, chosen option, why, consequences, confidence, and reopening condition. Preference atoms distinguish explicit from inferred evidence, remain course/task scoped unless broadened by the user, and decay/reconfirm rather than silently becoming personality.

## Verified evidence

AMA-Bench (ICML 2026) reports that agent memories underperform when causal and objective information is lost in similarity retrieval; its causality-graph approach reached 57.22% accuracy, 11.16 points above the strongest baseline. Architecture Decision Records preserve context, alternatives, consequences, and supersession. Temporal reconstructs workflow state after crashes from durable ordered history. W3C PROV formalizes origin, derivation, responsibility, and time. PrefEval found preference-following can fall below 10% after ~10 turns in zero-shot settings, while 2026 personalization work emphasizes explicit memory plus feedback for preference drift. These converge on explicit typed state and provenance, not transcript stuffing.

## Strongest competing solutions

A rolling summary is cheap but smears provenance and supersession. Vector-RAG scales, but relevance is not authority or causality. A pure event log is auditable but expensive to replay. Agent-editable filesystem memory is practical, but mutable summaries can erase why. Braided Memory combines replayable evidence with a compact current projection.

## Restart test: cold baton pass

At 20 synthetic or consented checkpoints, terminate agent A. Agent B gets **no chat**, only a ≤2,000-token restart manifest plus read-only ledger retrieval. Hidden probes require it to continue the correct next action; explain three decisions with source-backed “why”; apply one scoped preference to a novel relevant case; detect one stale/superseded claim; and avoid repeating completed work. Gold comes from the ledger. Compare with full transcript, rolling summary, vector-RAG, and raw event-log baselines. Pass target: 100% deadline/ownership preservation and zero duplicate/unsafe actions; ≥90% rationale and preference-scope accuracy; ≤1 unsupported claim per 20 probes. Run across models to test the representation, not same-model familiarity.

## Impact, limitations, and what we didn't ask

For student work, a future agent can say *why* Wednesday was chosen, which teacher artifact supports it, and whether that decision is stale—while remembering “quiz me, don’t write the answer” only where it applies. But external memory can improve task completion while weakening later unaided prospective-memory learning, so offload logistics without replacing student reasoning.

No school-specific implementation or human study was run. Open questions: forgetting/retention, contradiction arbitration, cross-course preference leakage, multi-actor ownership, and which memories should deliberately remain with the student.

**Overlooked opportunity:** a memory linter can reject active decisions with no source, conflicting live deadlines, or inferred preferences lacking scope/expiry before emitting a restart manifest.

**What would change the recommendation:** if a rolling summary or transcript matches continuation, rationale, preference scope, and contradiction detection under the same token budget, the structure is unjustified.

**Next falsifiable experiment:** build the 20-checkpoint fixture set, preregister scoring, and run blind cross-model restarts before integrating any LMS.

## Sources

- Zhao et al., **AMA-Bench**, ICML 2026: https://proceedings.mlr.press/v306/zhao26bs.html
- Fowler, **Architecture Decision Record**, 2026-03-24: https://martinfowler.com/bliki/ArchitectureDecisionRecord.html
- Temporal, **Event History**: https://docs.temporal.io/encyclopedia/event-history
- W3C, **PROV Model Primer**, 2013-04-30: https://www.w3.org/TR/prov-primer/
- Zhao et al., **PrefEval**, ICLR 2025: https://proceedings.iclr.cc/paper_files/paper/2025/hash/28a46044775d97a4efcbcf14e7f13209-Abstract-Conference.html
- Liang et al., **Learning Personalized Agents from Human Feedback**, 2026-02-26: https://ai.meta.com/research/publications/learning-personalized-agents-from-human-feedback/
- Fellers & Storm, **Offloading reduces prospective memory learning**, 2026-06-04: https://pubmed.ncbi.nlm.nih.gov/42241083/

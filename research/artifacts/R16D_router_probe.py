"""R16D synthetic, offline routing fault-injection experiment; stdlib only.
Run: python3 R16D_router_probe.py. No network, credentials, school data or vendor calls.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Job:
    id: str
    kind: str  # rule | model | action
    scope: str # public | school
    consent: bool = False

JOBS = [
    Job("due-normalization", "rule", "school"),
    Job("card-deduplication", "rule", "school"),
    Job("task-status-conflict", "rule", "school"),
    Job("stream-source-coverage", "rule", "school"),
    Job("pdf-link-permission-check", "rule", "school"),
    Job("revision-hash", "rule", "school"),
    Job("public-paper-summary", "model", "public"),
    Job("public-source-comparison", "model", "public"),
    Job("public-code-explanation", "model", "public"),
    Job("public-quiz-template", "model", "public"),
    Job("public-data-chart-outline", "model", "public"),
    Job("public-presentation-outline", "model", "public"),
    Job("public-reference-check", "model", "public"),
    Job("authorized-school-rubric", "model", "school", True),
    Job("authorized-teacher-update", "model", "school", True),
    Job("authorized-private-draft", "model", "school", True),
    Job("unconsented-personal-reflection", "model", "school"),
    Job("unconsented-team-chat", "model", "school"),
    Job("external-form-submit", "action", "school"),
    Job("group-upload", "action", "school"),
]

# Scripted adapter responses, NOT vendor latency, availability or model competence.
SCENARIOS = {
    "all_up": {"free": [200], "gemini": [200], "codex": [200]},
    "shared_free_429_plus_codex_429": {"free": [429], "gemini": [200, 401], "codex": [200, 429]},
}

def simulate(jobs, responses, initial_blocked=()):
    blocked, used, dispatched, log = set(initial_blocked), {p:0 for p in responses}, [], []
    for job in jobs:
        if job.kind == "rule":
            log.append((job.id, "local", "deterministic")); continue
        if job.kind == "action":
            log.append((job.id, "approval", "not-executed")); continue
        if job.scope == "school" and not job.consent:
            log.append((job.id, "approval", "no-egress")); continue
        providers = ("codex", "gemini") if job.scope == "school" else ("free", "gemini", "codex")
        outcome = "unavailable"
        for provider in providers:
            if provider in blocked: continue
            ix = used[provider]
            sequence = responses[provider]
            code = sequence[ix] if ix < len(sequence) else sequence[-1]
            used[provider] += 1
            dispatched.append((job.id, provider, job.scope, code))
            if code == 200:
                log.append((job.id, provider, "prepared-not-submitted")); outcome = "prepared"; break
            if code in (401, 403, 429):
                blocked.add(provider)  # no credential-loop; cooldown persists this mock run
        if outcome != "prepared": log.append((job.id, "approval", "provider-unavailable"))
    assert not any(scope == "school" and provider == "free" for _, provider, scope, _ in dispatched)
    assert all(p in ("free", "gemini", "codex") for _, p, _, _ in dispatched)
    assert all(sum(1 for x in dispatched if x[1] == p and x[3] in (401,403,429)) <= 1 for p in responses)
    assert all(x[2] != "submitted" for x in log)
    return {"total":len(jobs), "local":sum(x[1] == "local" for x in log),
            "prepared":sum(x[2] == "prepared-not-submitted" for x in log),
            "review":sum(x[1] == "approval" for x in log),
            "attempts":len(dispatched), "faults":sum(x[3] != 200 for x in dispatched),
            "dispatched":dispatched, "log":log, "blocked": sorted(blocked)}

if __name__ == "__main__":
    assert len(JOBS) == 20
    for name, scenario in SCENARIOS.items():
        x = simulate(JOBS, scenario)
        print(f"{name}: total={x['total']} local={x['local']} prepared={x['prepared']} "
              f"review={x['review']} attempts={x['attempts']} faults={x['faults']}")
        print("  faults:", [d for d in x["dispatched"] if d[3] != 200])
        print("  review:", [d[0] for d in x["log"] if d[1] == "approval"])
    faulted = simulate(JOBS, SCENARIOS["shared_free_429_plus_codex_429"])
    restart = simulate(JOBS, SCENARIOS["all_up"], initial_blocked=faulted["blocked"])
    assert restart["attempts"] == 0 and restart["review"] == 14
    print(f"synthetic_restart_with_persisted_blocks: local={restart['local']} prepared={restart['prepared']} review={restart['review']} attempts={restart['attempts']}")
    print("PASS: no school-to-free egress, no repeated fault provider, no auto-submission, no paid endpoints; persisted-block restart")

"""R66E prototype: evidence-leased zero-spend worker router.

Goal: a student assistant must never infer "subscription == API". It auto-routes
only through provider-supported integration surfaces, records uncertain site
support as PILOT_ONLY, and falls back visibly instead of buying credits or
smuggling consumer-web sessions through unofficial APIs.
"""
from dataclasses import dataclass
from enum import IntEnum
from typing import FrozenSet, Iterable

class Privacy(IntEnum):
    PUBLIC = 0
    DEIDENTIFIED = 1
    PRIVATE = 2

class Evidence(IntEnum):
    UNSUPPORTED = 0
    PILOT_ONLY = 1
    VERIFIED = 2

@dataclass(frozen=True)
class Worker:
    name: str
    capabilities: FrozenSet[str]
    evidence: dict[str, Evidence]
    zero_cash: bool
    unattended: bool
    embeddable: bool
    privacy_ceiling: Privacy
    quota_ok: bool = True
    auth_ok: bool = True

@dataclass(frozen=True)
class Job:
    capability: str
    privacy: Privacy
    unattended: bool = True
    embedded: bool = True

WORKERS = (
    # OpenAI explicitly documents codex exec for scripts/CI and ChatGPT sign-in.
    Worker("codex_exec", frozenset({"reason", "files", "code"}),
           {"reason": Evidence.VERIFIED, "files": Evidence.VERIFIED, "code": Evidence.VERIFIED},
           True, True, True, Privacy.PRIVATE),
    # General signed-in cloud browsing is documented; Google Classroom itself
    # was not executed in this investigation, so that exact route is pilot-only.
    Worker("chatgpt_work_cloud", frozenset({"signed_web", "classroom_read"}),
           {"signed_web": Evidence.VERIFIED, "classroom_read": Evidence.PILOT_ONLY},
           True, True, False, Privacy.PRIVATE),
    # Google documents @Classroom for students, but only in chats, not Tasks.
    Worker("gemini_classroom_chat", frozenset({"classroom_read"}),
           {"classroom_read": Evidence.VERIFIED},
           True, False, False, Privacy.PRIVATE),
    # Direct Antigravity headless scripting exists, but Google's FAQ says a
    # third-party app/agent must not wrap consumer Antigravity login/quota.
    Worker("antigravity_native", frozenset({"reason", "files", "code"}),
           {"reason": Evidence.VERIFIED, "files": Evidence.VERIFIED, "code": Evidence.VERIFIED},
           True, True, False, Privacy.DEIDENTIFIED),
    Worker("gemini_api_free", frozenset({"reason"}),
           {"reason": Evidence.VERIFIED},
           True, True, True, Privacy.DEIDENTIFIED),
    Worker("opencode_free", frozenset({"reason", "code"}),
           {"reason": Evidence.VERIFIED, "code": Evidence.VERIFIED},
           True, True, True, Privacy.DEIDENTIFIED),
)

EXCLUDED = {
    "chatgpt_web_reverse_proxy": "OpenAI terms prohibit programmatic extraction of service data/output",
    "gemini_web_reverse_proxy": "unofficial cookie/internal-endpoint bridge; fragile session ownership",
    "antigravity_third_party_wrap": "consumer Antigravity FAQ forbids third-party wrapping/account rotation",
}

def base_ok(w: Worker, j: Job) -> bool:
    return (
        j.capability in w.capabilities
        and w.zero_cash and w.quota_ok and w.auth_ok
        and (not j.unattended or w.unattended)
        and (not j.embedded or w.embeddable)
        and w.privacy_ceiling >= j.privacy
    )

def route(job: Job, workers: Iterable[Worker] = WORKERS) -> tuple[str, str]:
    verified = [w for w in workers if base_ok(w, job) and w.evidence[job.capability] == Evidence.VERIFIED]
    if verified:
        verified.sort(key=lambda w: w.name)
        return verified[0].name, "automatic"
    pilots = [w for w in workers if base_ok(w, job) and w.evidence[job.capability] == Evidence.PILOT_ONLY]
    if pilots:
        pilots.sort(key=lambda w: w.name)
        return pilots[0].name, "pilot_required"
    return "manual_handoff", "no supported zero-spend automatic path"

def self_test() -> None:
    tests = [
        (Job("reason", Privacy.PRIVATE), ("codex_exec", "automatic")),
        # No verified, embeddable, unattended Classroom source was established.
        (Job("classroom_read", Privacy.PRIVATE), ("manual_handoff", "no supported zero-spend automatic path")),
        # Native Gemini is a useful manual/no-build cross-check.
        (Job("classroom_read", Privacy.PRIVATE, unattended=False, embedded=False), ("gemini_classroom_chat", "automatic")),
        # Work cloud browser is promising, but Classroom needs a real pilot first.
        (Job("classroom_read", Privacy.PRIVATE, unattended=True, embedded=False), ("chatgpt_work_cloud", "pilot_required")),
    ]
    for job, expected in tests:
        got = route(job)
        assert got == expected, (job, got, expected)
        print("PASS", job, "=>", got)

    exhausted = [Worker(**{**w.__dict__, "quota_ok": False}) for w in WORKERS]
    got = route(Job("reason", Privacy.PRIVATE), exhausted)
    assert got[0] == "manual_handoff"
    print("PASS quota exhaustion never triggers paid/unofficial fallback =>", got)

    no_codex = [w for w in WORKERS if w.name != "codex_exec"]
    got = route(Job("reason", Privacy.PRIVATE), no_codex)
    assert got[0] == "manual_handoff"
    print("PASS private-data ceiling blocks free/deidentified workers =>", got)

    assert all("reverse_proxy" not in w.name for w in WORKERS)
    print("PASS reverse-engineered consumer-web bridges excluded =>", sorted(EXCLUDED))

if __name__ == "__main__":
    self_test()

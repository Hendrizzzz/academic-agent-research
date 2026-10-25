from dataclasses import dataclass, field
from typing import Dict

@dataclass(frozen=True)
class Fact:
    value: object
    source: str
    observed_at: str
    authority: str = "teacher"

@dataclass
class TaskContract:
    fields: Dict[str, Fact] = field(default_factory=dict)
    requirements: Dict[str, Fact] = field(default_factory=dict)
    ai_policy: Dict[str, Fact] = field(default_factory=dict)

    def apply(self, target: str, key: str, fact: Fact) -> None:
        bucket = getattr(self, target)
        old = bucket.get(key)
        # Explicit field-targeted changes replace only the same field.
        if old is None or fact.observed_at >= old.observed_at:
            bucket[key] = fact

def build_contract() -> TaskContract:
    c = TaskContract()
    guide = "guide_pdf_2026-09-09"
    stream = "stream_2026-09-29"
    submission = "assignment_2026-10-05"

    c.apply("fields", "presentation_minutes", Fact("10-15", guide, "2026-09-09"))
    c.apply("requirements", "ethical_issues_min", Fact(3, guide, "2026-09-09"))
    c.apply("requirements", "ethical_frameworks_min", Fact(2, guide, "2026-09-09"))
    c.apply("requirements", "credible_sources", Fact(True, guide, "2026-09-09"))
    c.apply("requirements", "multiple_sides", Fact(True, guide, "2026-09-09"))
    c.apply("requirements", "defended_judgment", Fact(True, guide, "2026-09-09"))

    c.apply("ai_policy", "research", Fact("allowed_with_verification", guide, "2026-09-09"))
    c.apply("ai_policy", "organization", Fact("allowed", guide, "2026-09-09"))
    c.apply("ai_policy", "practice", Fact("allowed", guide, "2026-09-09"))
    c.apply("ai_policy", "live_qna", Fact("prohibited", guide, "2026-09-09"))

    # Later Stream timing overrides only timing, not rubric/content rules.
    c.apply("fields", "case_minutes", Fact(8, stream, "2026-09-29"))
    c.apply("fields", "qna_minutes", Fact(8, stream, "2026-09-29"))
    c.apply("fields", "transition_minutes", Fact(4, stream, "2026-09-29"))
    c.apply("fields", "slot_minutes", Fact(20, stream, "2026-09-29"))
    c.apply("fields", "presentation_minutes", Fact(8, stream, "2026-09-29"))

    # Submission mechanics are separate from group identity.
    c.apply("fields", "upload_owner", Fact("group_leader_only", submission, "2026-10-05"))
    c.apply("fields", "student_group_identity", Fact(None, submission, "2026-10-05"))
    return c

def run() -> None:
    c = build_contract()
    checks = {
        "later_schedule_overrides_only_timing": c.fields["presentation_minutes"].value == 8,
        "rubric_issue_count_survives_schedule_change": c.requirements["ethical_issues_min"].value == 3,
        "framework_count_survives_schedule_change": c.requirements["ethical_frameworks_min"].value == 2,
        "live_qna_ai_remains_blocked": c.ai_policy["live_qna"].value == "prohibited",
        "research_ai_is_not_globally_blocked": c.ai_policy["research"].value == "allowed_with_verification",
        "upload_owner_is_explicit": c.fields["upload_owner"].value == "group_leader_only",
        "group_identity_stays_unknown": c.fields["student_group_identity"].value is None,
        "slot_breakdown_sums_to_20": sum(c.fields[k].value for k in ("case_minutes","qna_minutes","transition_minutes")) == c.fields["slot_minutes"].value,
        "credible_sources_persist": c.requirements["credible_sources"].value is True,
        "defended_judgment_persists": c.requirements["defended_judgment"].value is True,
    }
    failed = [name for name, ok in checks.items() if not ok]
    print(f"{len(checks) - len(failed)}/{len(checks)} checks passed")
    if failed:
        raise SystemExit("failed: " + ", ".join(failed))

if __name__ == "__main__":
    run()

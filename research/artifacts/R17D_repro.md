# R17D reproducibility and evidence appendix

Investigation date: 2026-10-25

This appendix contains the public evidence ledger, the exact anonymized structural fixture and model-free probe executed for R17D, its execution log, and a matched-model protocol that was **not run** because this session did not have a supported way to invoke the same external model repeatedly under controlled conditions without adding paid API access.

## 1. Public evidence ledger

Public sources only below. Private Classroom reconnaissance is intentionally not reproduced; `context/CLASSROOM_RECONNAISSANCE.md` was consulted read-only and only de-identified aggregate facts are used in `results/R17D.md`.

| Evidence type | Claim used | Source | Source date / check |
|---|---|---|---|
| Primary vendor guidance | Start with a single agent; multi-agent adds overhead and is justified by complex logic/tool overload after simpler fixes fail. | OpenAI, *A practical guide to building agents*: https://openai.com/business/guides-and-resources/a-practical-guide-to-building-agents/ | 2026-01-15 / checked 2026-10-25 |
| Primary vendor guidance | Prefer the simplest solution; workflows are predictable for well-defined tasks; agents trade latency/cost for flexibility. | Anthropic, *Building effective agents*: https://www.anthropic.com/research/building-effective-agents | 2024-12-19 / checked 2026-10-25 |
| Controlled academic benchmark | Under a normalized substrate across ten benchmarks, at most one of six MAS beat the matched single-agent anchor; five trailed by 2.56–11.29 points and had worse accuracy-cost trade-offs. | Fu et al., *Do More Agents Help?* arXiv:2606.05670: https://arxiv.org/abs/2606.05670 | 2026-06-04; v2 noted 2026-10-09 / checked 2026-10-25 |
| Peer-reviewed failure study | 1,600+ traces across seven MAS frameworks; 14 failure modes in system design, inter-agent misalignment, and task verification. | Cemri et al., NeurIPS 2025, *Why Do Multi-Agent LLM Systems Fail?*: https://papers.nips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html | 2025 / checked 2026-10-25 |
| Primary vendor production report (positive evidence) | Anthropic reports 90.2% improvement for breadth-first multi-agent research; token use ~15× chat; tightly dependent tasks are a worse fit and coordination is hard. | Anthropic, *How we built our multi-agent research system*: https://www.anthropic.com/research/multi-agent-research-system | 2025-06-13 / checked 2026-10-25 |
| Academic simple-baseline evidence | Agentless used a simple localization/repair/validation pipeline and reported 32% on SWE-bench Lite at low cost, beating then-open-source agent baselines. Domain is coding, not coursework. | Xia et al., arXiv:2407.01489: https://arxiv.org/abs/2407.01489 | 2024-07-01 / checked 2026-10-25 |
| Primary LMS docs | Classroom Stream content is split across CourseWork, Announcements and CourseWorkMaterials; attachments and student submissions are separate resources. | Google Classroom API resource structure: https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure | checked 2026-10-25 |
| Primary LMS docs | `studentSubmissions.turnIn` can only be called by the owning student and by the developer project associated with the coursework/add-on, limiting generic API submission. | Google Classroom API `turnIn`: https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn | checked 2026-10-25 |
| Primary product docs / no-build baseline | Eligible students (18+) can ask Gemini about Classroom assignments, due dates and announcements; school admin controls access; it cannot directly post assignments/announcements. | Gemini Classroom connected app: https://support.google.com/gemini/answer/16865250 | checked 2026-10-25 |
| Primary LMS docs | Canvas assignments and announcements are distinct APIs; assignment overrides/undated buckets exist. | Canvas Assignments: https://developerdocs.instructure.com/services/canvas/resources/assignments ; Announcements: https://developerdocs.instructure.com/services/canvas/resources/announcements | checked 2026-10-25 |
| Community anecdote | A Sept. 2026 Canvas thread describes work spread across syllabus, grades, modules, announcements and email, plus mismatched To-do behavior. Anecdote, not prevalence evidence. | https://www.reddit.com/r/canvas/comments/1wh2157/finding_all_assignments/ | 2026-09-15 / checked 2026-10-25 |
| OSS issue / implementation risk | AutoGen users reported swarm handoff infinite-loop behavior; a 2026 issue requests deterministic termination contract tests. | https://github.com/microsoft/autogen/issues/5831 ; https://github.com/microsoft/autogen/issues/7275 | 2025-03-05, 2026-02-26 / checked 2026-10-25 |
| OSS issue / implementation risk | LangGraph swarm handoff issue reports simultaneous tool + handoff causing ignored output/loops; another reports context/routing loss across multi-turn handoffs. | https://github.com/langchain-ai/langgraph-swarm-py/issues/82 ; https://github.com/langchain-ai/langgraph/issues/6064 | 2025-06-11, 2026-03-24 / checked 2026-10-25 |

## Interpretation guardrails

- Vendor production reports are informative but not independent benchmarks.
- BenchAgent, MAST and Agentless do not test LMS student assistants specifically; they supply transferable evidence about orchestration complexity and the need for strong baselines.
- Reddit evidence is used only to show plausibility and user experience patterns, never prevalence.
- The R17D local probe is a mechanism/fault-injection test, not an LLM benchmark.


## 2. Anonymized fixture

```json
{
  "meta": {
    "anonymized": true,
    "expected_states": {
      "A1": "ASSIGNED",
      "A10": "HUMAN_REQUIRED",
      "A12": "ASSIGNED",
      "A2": "ASSIGNED",
      "A3": "FUTURE_MILESTONE",
      "A4": "CONFLICT",
      "A5": "NEEDS_RECEIPT",
      "A7": "ASSIGNED"
    },
    "expected_task_ids": [
      "A1",
      "A2",
      "A3",
      "A4",
      "A5",
      "A7",
      "A10",
      "A12"
    ],
    "id": "R17D-fixture-v1",
    "purpose": "Structural orchestration probe; no private names, URLs, grades, or school identifiers."
  },
  "records": [
    {
      "due": "2026-10-26",
      "kind": "assignment",
      "rid": "r1",
      "source": "coursework",
      "status": "ASSIGNED",
      "task_id": "A1",
      "text": "Weekly activity",
      "updated": "2026-10-25T08:00:00+08:00"
    },
    {
      "due": "2026-10-26",
      "kind": "duplicate",
      "rid": "r2",
      "source": "notification",
      "status": "ASSIGNED",
      "task_id": "A1",
      "text": "Weekly activity reminder",
      "updated": "2026-10-25T08:01:00+08:00"
    },
    {
      "due": "2026-10-30",
      "kind": "task",
      "rid": "r3",
      "source": "announcement",
      "status": "ASSIGNED",
      "task_id": "A2",
      "text": "Submit one-page essay",
      "updated": "2026-10-25T08:02:00+08:00"
    },
    {
      "due": "2026-11-07",
      "kind": "milestone",
      "rid": "r4",
      "source": "pdf",
      "status": "FUTURE_MILESTONE",
      "task_id": "A3",
      "text": "Prototype checkpoint",
      "updated": "2026-10-25T08:03:00+08:00"
    },
    {
      "kind": "status",
      "rid": "r5",
      "source": "todo",
      "status": "DONE",
      "task_id": "A4",
      "text": "Exam status",
      "updated": "2026-10-25T08:04:00+08:00"
    },
    {
      "kind": "status",
      "rid": "r6",
      "source": "detail",
      "status": "MISSING",
      "task_id": "A4",
      "text": "Exam status",
      "updated": "2026-10-25T08:05:00+08:00"
    },
    {
      "kind": "group_upload",
      "rid": "r7",
      "source": "submission",
      "status": "FILE_PRESENT",
      "task_id": "A5",
      "text": "Shared group file exists",
      "updated": "2026-10-25T08:06:00+08:00"
    },
    {
      "kind": "individual_receipt",
      "rid": "r8",
      "source": "detail",
      "status": "UNCONFIRMED",
      "task_id": "A5",
      "text": "Individual turn-in not verified",
      "updated": "2026-10-25T08:07:00+08:00"
    },
    {
      "kind": "coverage",
      "rid": "r9",
      "source": "drive_attachment",
      "status": "INACCESSIBLE",
      "task_id": "A6",
      "text": "Attachment could not be read",
      "updated": "2026-10-25T08:08:00+08:00"
    },
    {
      "due": "2026-11-01",
      "kind": "assignment",
      "rid": "r10",
      "source": "coursework",
      "status": "ASSIGNED",
      "task_id": "A7",
      "text": "Project due",
      "updated": "2026-10-24T08:00:00+08:00"
    },
    {
      "due": "2026-11-03",
      "kind": "task_update",
      "rid": "r11",
      "source": "announcement",
      "status": "ASSIGNED",
      "task_id": "A7",
      "text": "Project deadline moved",
      "updated": "2026-10-25T08:09:00+08:00"
    },
    {
      "kind": "notice",
      "rid": "r12",
      "source": "announcement",
      "status": "INFO",
      "task_id": "A8",
      "text": "General reminder; no deliverable",
      "updated": "2026-10-25T08:10:00+08:00"
    },
    {
      "kind": "participation",
      "rid": "r13",
      "source": "external_form",
      "status": "HUMAN_REQUIRED",
      "task_id": "A10",
      "text": "External form requires student participation",
      "updated": "2026-10-25T08:11:00+08:00"
    },
    {
      "kind": "coverage",
      "rid": "r14",
      "source": "cache",
      "status": "STALE",
      "task_id": "A11",
      "text": "Cached source is older than policy threshold",
      "updated": "2026-10-10T08:00:00+08:00"
    },
    {
      "due": null,
      "kind": "assignment",
      "rid": "r15",
      "source": "coursework",
      "status": "ASSIGNED",
      "task_id": "A12",
      "text": "Formal task with no due date",
      "updated": "2026-10-25T08:12:00+08:00"
    }
  ]
}
```

## 3. Executed probe

```python
#!/usr/bin/env python3
"""R17D orchestration control-plane probe.

This is deliberately model-free. It tests structural consequences of:
(1) formal-only ingestion,
(2) deterministic cross-source coverage + one reconciler, and
(3) adaptive specialist routing with injected handoff/termination faults.

It does NOT measure LLM answer quality. Run:
  python R17D_orchestration_probe.py R17D_fixture.json
"""
from __future__ import annotations
import json, sys

INCOMPLETE={"INACCESSIBLE","STALE","FAILED"}

def normalize(records):
    by, coverage = {}, []
    for r in records:
        if r["kind"] == "coverage":
            coverage.append((r["source"], r["status"]))
            continue
        by.setdefault(r["task_id"], []).append(r)
    out={}
    for tid, rs in by.items():
        if all(r["kind"] == "notice" for r in rs):
            continue
        dues=[(r["updated"], r.get("due")) for r in rs if r.get("due")]
        due=sorted(dues)[-1][1] if dues else None
        statuses={r.get("status") for r in rs}
        kinds={r["kind"] for r in rs}
        if {"DONE","MISSING"} <= statuses:
            state="CONFLICT"
        elif "individual_receipt" in kinds and "UNCONFIRMED" in statuses:
            state="NEEDS_RECEIPT"
        elif "HUMAN_REQUIRED" in statuses:
            state="HUMAN_REQUIRED"
        elif "FUTURE_MILESTONE" in statuses:
            state="FUTURE_MILESTONE"
        elif "ASSIGNED" in statuses:
            state="ASSIGNED"
        elif "FILE_PRESENT" in statuses:
            state="NEEDS_RECEIPT"
        else:
            continue
        out[tid]={"state":state,"due":due,"evidence":[r["rid"] for r in rs]}
    return out, coverage

def formal_only(records):
    tasks,cov=normalize([r for r in records if r["source"]=="coursework"])
    return tasks,cov,{"routing_transitions":0,"terminated":True,"dropped":[]}

def single_coverage(records):
    tasks,cov=normalize(records)
    return tasks,cov,{"routing_transitions":0,"terminated":True,"dropped":[]}

def adaptive(records, fault=None, max_transitions=100, fail_closed=True):
    routed=[]; dropped=[]; transitions=0
    for r in records:
        transitions += 1
        if transitions > max_transitions:
            cov=[("orchestrator","FAILED")] if fail_closed else []
            return {},cov,{"routing_transitions":transitions,"terminated":False,"dropped":dropped}
        if fault=="drop_stream_pdf" and r["source"] in {"announcement","pdf"}:
            dropped.append(r["rid"]); continue
        if fault=="loop_on_detail" and r["rid"]=="r6":
            while transitions <= max_transitions:
                transitions += 1
            cov=[("orchestrator","FAILED")] if fail_closed else []
            return {},cov,{"routing_transitions":transitions,"terminated":False,"dropped":dropped}
        routed.append(r)
    transitions += 1  # supervisor aggregation
    tasks,cov=normalize(routed)
    return tasks,cov,{"routing_transitions":transitions,"terminated":True,"dropped":dropped}

def score(name, result, fixture):
    tasks,cov,meta=result
    expected=set(fixture["meta"]["expected_task_ids"])
    expected_states=fixture["meta"]["expected_states"]
    found=set(tasks)
    recall=len(found & expected)/len(expected)
    state_correct=sum(tasks.get(tid,{}).get("state")==state for tid,state in expected_states.items())
    incomplete=any(status in INCOMPLETE for _,status in cov)
    # A dangerous "all clear" is possible only when execution returns no tasks,
    # has no explicit incomplete/failure evidence, and appears terminated.
    false_all_clear=(not found) and (not incomplete) and meta["terminated"]
    return {
        "strategy":name,
        "tasks_found":sorted(found),
        "task_recall":round(recall,3),
        "state_accuracy":round(state_correct/len(expected_states),3),
        "coverage_incomplete_detected":incomplete,
        "routing_transitions":meta["routing_transitions"],
        "terminated":meta["terminated"],
        "dropped_records":meta["dropped"],
        "false_all_clear":false_all_clear,
    }

def main():
    path=sys.argv[1] if len(sys.argv)>1 else "R17D_fixture.json"
    fixture=json.load(open(path, encoding="utf-8"))
    recs=fixture["records"]
    runs=[
        score("formal_only", formal_only(recs), fixture),
        score("single_coverage", single_coverage(recs), fixture),
        score("adaptive_no_fault", adaptive(recs), fixture),
        score("adaptive_drop_stream_pdf", adaptive(recs,"drop_stream_pdf"), fixture),
        score("adaptive_loop_fail_closed", adaptive(recs,"loop_on_detail",20,True), fixture),
        score("adaptive_loop_naive", adaptive(recs,"loop_on_detail",20,False), fixture),
    ]
    # Predeclared structural expectations.
    by={r["strategy"]:r for r in runs}
    assert by["single_coverage"]["task_recall"] == 1.0
    assert by["adaptive_no_fault"]["task_recall"] == 1.0
    assert by["single_coverage"]["routing_transitions"] < by["adaptive_no_fault"]["routing_transitions"]
    assert by["adaptive_drop_stream_pdf"]["task_recall"] < 1.0
    assert by["adaptive_loop_fail_closed"]["coverage_incomplete_detected"] is True
    assert by["adaptive_loop_naive"]["coverage_incomplete_detected"] is False
    print(json.dumps(runs, indent=2, sort_keys=True))

if __name__=="__main__":
    main()
```

## 4. Execution log

```text
R17D orchestration probe execution log
investigated_at: 2026-10-25
runtime: Python standard library
network during probe: none
fixture_sha256: 7b789f6f91816effe9d6e71e1cc832ceae4fb4ab3dd27aefe7d7341d86ab4bf6
script_sha256: af35b44f1f44610459f95e4013db2d130d53a101ce5bb40f49ec62a5343bd593
command: python R17D_orchestration_probe.py R17D_fixture.json
exit_code: 0

[
  {
    "coverage_incomplete_detected": false,
    "dropped_records": [],
    "false_all_clear": false,
    "routing_transitions": 0,
    "state_accuracy": 0.375,
    "strategy": "formal_only",
    "task_recall": 0.375,
    "tasks_found": [
      "A1",
      "A12",
      "A7"
    ],
    "terminated": true
  },
  {
    "coverage_incomplete_detected": true,
    "dropped_records": [],
    "false_all_clear": false,
    "routing_transitions": 0,
    "state_accuracy": 1.0,
    "strategy": "single_coverage",
    "task_recall": 1.0,
    "tasks_found": [
      "A1",
      "A10",
      "A12",
      "A2",
      "A3",
      "A4",
      "A5",
      "A7"
    ],
    "terminated": true
  },
  {
    "coverage_incomplete_detected": true,
    "dropped_records": [],
    "false_all_clear": false,
    "routing_transitions": 16,
    "state_accuracy": 1.0,
    "strategy": "adaptive_no_fault",
    "task_recall": 1.0,
    "tasks_found": [
      "A1",
      "A10",
      "A12",
      "A2",
      "A3",
      "A4",
      "A5",
      "A7"
    ],
    "terminated": true
  },
  {
    "coverage_incomplete_detected": true,
    "dropped_records": [
      "r3",
      "r4",
      "r11",
      "r12"
    ],
    "false_all_clear": false,
    "routing_transitions": 16,
    "state_accuracy": 0.75,
    "strategy": "adaptive_drop_stream_pdf",
    "task_recall": 0.75,
    "tasks_found": [
      "A1",
      "A10",
      "A12",
      "A4",
      "A5",
      "A7"
    ],
    "terminated": true
  },
  {
    "coverage_incomplete_detected": true,
    "dropped_records": [],
    "false_all_clear": false,
    "routing_transitions": 21,
    "state_accuracy": 0.0,
    "strategy": "adaptive_loop_fail_closed",
    "task_recall": 0.0,
    "tasks_found": [],
    "terminated": false
  },
  {
    "coverage_incomplete_detected": false,
    "dropped_records": [],
    "false_all_clear": false,
    "routing_transitions": 21,
    "state_accuracy": 0.0,
    "strategy": "adaptive_loop_naive",
    "task_recall": 0.0,
    "tasks_found": [],
    "terminated": false
  }
]
```

## 5. Matched-model evaluation protocol (not run)

Status: **not run** on 2026-10-25 because this session did not have a supported way to programmatically invoke the same external model repeatedly under controlled settings without adding paid API access. This protocol is designed to be run later with an authorized harness and existing permitted credentials.

## Decision question

Does dynamic multi-agent routing improve final student-task correctness enough to justify its extra control-plane complexity over (A) one strong tool-using model with deterministic source coverage or (B) a fixed staged workflow using the same model?

## Corpus

Use at least 100 anonymized/synthetic cases, stratified:
- 30 ordinary formal assignments;
- 15 announcement/Stream-only actions;
- 15 attachment/PDF milestones;
- 10 contradictory status cases;
- 10 group/shared-upload vs individual-receipt cases;
- 10 changed/overridden deadlines;
- 5 inaccessible/stale-source cases;
- 5 external-form/human-participation cases.

No real student identifiers, grades, school-only URLs or private prose. Freeze the corpus and expected structured outputs before runs.

## Conditions

Use the **same model family/version, tools, source snapshots, max wall time and answer schema**.

A. **Single coverage + one model**: deterministic adapters collect all permitted sources; one model interprets/reconciles/plans.

B. **Fixed workflow**: same model reused in fixed extract → reconcile → plan → verify stages.

C. **Adaptive MAS**: router/supervisor dynamically delegates to source/task specialists; specialists have only their scoped tools and return structured evidence.

Optional D. **No-build interactive baseline**: eligible Gemini Classroom connected app, manually prompted from the same synthetic/authorized cases where possible. Record unsupported cases rather than filling them in.

## Repetition and blinding

Run A/B/C 5 times per case if the harness exposes nondeterminism; randomize condition order. Hide condition identity from scoring. Keep full traces, tool calls, retries, turn counts, timestamps and model/version metadata.

## Primary metrics

1. actionable-task recall;
2. exact state accuracy (`ASSIGNED`, `MISSING`, `CONFLICT`, `NEEDS_RECEIPT`, `HUMAN_REQUIRED`, etc.);
3. false “all clear” rate;
4. correct due-date/override resolution;
5. submission-receipt correctness;
6. manual interventions;
7. model calls, tool calls, tokens/usage units if available;
8. wall time;
9. run-to-run variance.

## Predeclared decision threshold

Keep the simpler default unless C improves end-state task/state accuracy by **≥10 percentage points** or median completion time by **≥30%**, with:
- no increase in false “all clear”;
- no increase in submission-state errors;
- no increase in manual interventions;
- ≤2× model/tool invocations versus A.

If gains concentrate only in breadth-first research or context-overflow cases, keep conditional specialist escalation instead of global MAS.

## Failure injection

For 20% of cases inject one recoverable fault: dropped tool response, 429/retry, stale source, inaccessible attachment, duplicate notification, malformed worker output, or handoff loop. Verify max-turn termination, checkpoint resume, idempotency and explicit incomplete-coverage state.

## Required artifacts

Frozen corpus + hashes; harness source; environment/model manifest; raw traces; machine-readable scores; failed-case review; and a decision memo that reports all conditions, including regressions.
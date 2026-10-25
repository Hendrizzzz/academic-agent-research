---
id: NUX03
status: done
investigated_at: 2026-10-25
---

# NUX03 — In-Classroom contextual companion

## Bottom line

**Do not build another assignment planner or generic LMS chatbot yet.** First benchmark the Google-native no-build path: Gemini can already use Classroom assignments, details and announcements for eligible school accounts, while Classroom's own Gemini experience can ground help in assignment instructions/materials. If that path misses cross-source obligations, the differentiated product is a **read-only “Evidence Lens”**: a Chrome side panel shown only inside Classroom, API-first and page-context second, whose job is provenance, dependencies, conflicts and coverage—not writing or submitting work.

## Verified evidence

The private 2026-10-25 reconnaissance found a formal-task model was insufficient: an actionable requirement existed only in Stream; future milestones lived inside a linked PDF; comments carried meaningful updates; To-do and assignment detail disagreed on status; group work could have one uploader but a different per-student state; and external forms/handoffs existed. These are de-identified observations, not universal Classroom behavior. See [the original private evidence](../context/CLASSROOM_RECONNAISSANCE.md).

Google's official resource model separately exposes CourseWork, Announcements, CourseWorkMaterials and StudentSubmissions. CourseWork includes materials, due date/time and update time, but the published primary resources expose no general class/private-comment resource. Classroom push feeds cover roster and coursework/submission changes, not a documented complete stream of announcement/material/comment/file-content changes. An API-only “all clear” is therefore unsafe without explicit source coverage. Chrome's Side Panel and isolated content-script model supports a narrow in-context companion with minimal site permissions.

Sources (accessed 2026-10-25): [Gemini Classroom connected app](https://support.google.com/gemini/answer/16865250), [Gemini in Classroom](https://support.google.com/edu/classroom/answer/15410566), [Classroom API structure](https://developers.google.com/workspace/classroom/guides/key-concepts/api-structure), [CourseWork](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork), [push notifications](https://developers.google.com/workspace/classroom/best-practices/push-notifications), [Chrome Side Panel](https://developer.chrome.com/docs/extensions/reference/api/sidePanel), [content scripts](https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts).

## Design consequence and simulated comparison

Keep the Lens collapsed. Interrupt only for **(1)** a hidden obligation, **(2)** newer evidence that changes the current task, or **(3)** contradiction/coverage failure. Show four compact rows: current requirement; newer context; dependencies; confidence/unknowns. Every claim opens its exact source. “Not checked,” “unavailable,” “stale,” and “conflicting” are first-class states. NUX03 adds no write actions.

A deterministic cognitive walkthrough over four de-identified/synthetic seeds—not a human study—counted **17 native navigation/source-open operations versus 8 with the Lens**. This does not establish faster completion or lower cognitive load. See [evidence and protocol](../research/NUX03_EVIDENCE.md) and the [interactive synthetic prototype](../prototypes/NUX03-context-lens.html).

## Strongest alternatives

**No-build:** Gemini + native Classroom wins if it finds the same hidden obligations/conflicts. **Adjacent OSS:** LintLearn validates a Manifest V3 LMS side-panel pattern for Canvas/Blackboard; BetterCampus validates a local-first Canvas rail with source trails; ClassFetch demonstrates a narrow Classroom content-script extension. None is a drop-in, zero-extra-cash replacement for this exact evidence problem.

## What we didn't ask

Can Gemini discover Stream-only prose, visible comment changes and transitive PDF milestones? How quickly would Classroom DOM changes break a gap-filler? Would rare proactive cues still become ignorable? Could the product shrink further to a provenance/conflict badge with no LLM?

## What would change my recommendation

Do not build if Gemini/native reaches **≥95% seeded obligation/conflict recall** with equal or lower effort. Prefer a manual local “capture this source” clipper if exact-source attribution from API + page context is unreliable.

## Next falsifiable experiment

Counterbalance native Classroom, Evidence Lens and eligible Gemini/Classroom across 12–20 consenting students on a synthetic fixture. Measure obligation recall, false-complete judgments, source verification, navigation, task time and unnecessary interruptions; reject the Lens if it adds no meaningful accuracy/effort benefit.

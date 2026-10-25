---
id: NCL04
status: done
investigated_at: 2026-10-25
---

# NCL04 — Cross-account and browser-only school materials

**Bottom line.** A Classroom attachment that opens in a signed-in browser but returns 404 through a separate Drive connector is **not evidence that the file is gone**. [Google's own Drive guide](https://developers.google.com/workspace/drive/api/guides/handle-errors) says 404 can mean “not accessible” or “nonexistent”. The leading *untested* candidates are a different Google principal, different OAuth scopes/Workspace admin approval, a missing link-sharing resource key, an unsupported attachment/export type, or a shared-drive request flag. The school case did not isolate which one occurred.

**Real-case evidence.** The [private 2026-10-25 reconnaissance](../context/CLASSROOM_RECONNAISSANCE.md) directly compared the signed-in browser to read-only connected Drive queries: multiple linked PDFs rendered in the browser; connector file-metadata lookups returned 404; direct-child listings of course folders showed no files. It did **not** establish token identity, scopes, resource keys, owner ACLs or the folder ancestry of each attachment. The browser's account-index parameter is not a connector identity assertion. [Coursework metadata rights](https://developers.google.com/workspace/classroom/guides/manage-coursework) also do not confer Drive file rights. Do not turn “not returned by connector” into a student-facing “not assigned”.

**Recommendation.** Start with the **zero-build path**: one school-account browser profile, a small source-linked checklist, allowed previews/downloads, and manual verification for exceptions. If that becomes repetitive, add a **local-first hybrid**, not a credential-stealing browser crawler: explicit student OAuth for authorized read-only Classroom/Drive operations plus an opt-in, narrowly permissioned browser capture for genuinely browser-only instructions. Distinguish **seen in Classroom**, **content verified**, **preview-only**, **blocked**, **stale**, and **submitted with receipt**. Do not automatically republish private attachments to AI providers or treat disabled downloads as a challenge to evade. This architecture serves actual Stream/PDF/group-work gaps without requiring a whole new academic platform.

**Genuine alternatives.** [ClassFetch](https://github.com/DeeptejD/ClassFetch) is a maintained free extension for batch downloading rendered Drive attachments; its own documentation says it requires scrolling and skips native Docs/Slides links. [Singularity](https://github.com/amolvenkataraman/singularity) offers an API-based, resumable local archive concept but requires configuration and is untested here. [Google Classroom's student data export](https://support.google.com/edu/classroom/answer/10204459?hl=en) may help archive personal submissions but does not document a complete teacher-post/attachment inventory and may be limited by the school. None is a verified complete task monitor; an extension is not a substitute for a provenance ledger.

**Next falsifiable experiment.** With owner-consented dummy files only, compare the *same* PDF, native Doc and external link in (A) a known school browser profile and (B) a separately authorized, verified-same-principal read-only OAuth client. Vary one factor at a time: account selection, granted Drive scope, link key, shared-drive flag; record HTTP class, permitted preview/export state, and source coverage **without IDs or secrets**. A successful same-principal read after adding the resource key supports the link-key hypothesis *for that dummy file*, not a diagnosis of the historical school 404. A persistent 404 remains ACL/deletion-ambiguous until owner verification.

**What we didn't ask.** Does the institution forbid third-party apps? Does the teacher grant only browser preview rather than download? Can a school account be deprovisioned next term? How should the student preserve an inaccessible rubric's *existence* without copying restricted contents? Could teachers publish an accessible alternative instead?

**What would change my recommendation.** If a consented same-identity OAuth run retrieves nearly every relevant file and post at low maintenance, favor the no-browser API route. If OAuth is institutionally blocked or browser coverage remains incomplete, favor explicit manual capture and owner clarification over more automation. No real school access test or user study was conducted in NCL04.

## Separate evidence and executed synthetic fixture

- [Access-boundary Mermaid diagram, detailed diagnostic procedure, source ledger, safe output schema](../research/artifacts/NCL04_ACCESS_EVIDENCE.md).
- [Runnable offline diagnostic fixture](../research/artifacts/NCL04_access_probe.py): **12/12 synthetic classification assertions and 4 non-leak canary assertions passed locally** on 2026-10-25; zero network calls. This does not demonstrate live Google compatibility.
- Novel follow-up investigations: [Emergent questions](../research/EMERGENT_QUESTIONS.md) (preview ≠ export/retention authority; owner-side 404 confirmation).

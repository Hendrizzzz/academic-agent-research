# NCL05 evidence — human versus machine task boundaries

**Investigation date:** 2026-10-25  
**Scope:** Public/authorized read-only research plus the private Classroom reconnaissance. No school account was changed, no quiz was opened/submitted, no social interaction occurred, and no submission automation was tested against a live course.

## 1. Private seed evidence (de-identified)

Source: [context/CLASSROOM_RECONNAISSANCE.md](../../context/CLASSROOM_RECONNAISSANCE.md).

The real current-course reconnaissance contains several distinct handoff classes:

- recurrent participation tasks that branch on whether the student actually attended and require event facts plus a photo when attendance occurred;
- personal journal work requiring the student's own first-person reflection, handwritten on paper and photographed, with explicit prohibition on AI-generated personal reflection;
- a group case-study project where AI can assist learning/organization/research/practice but the student must understand and verify the work and may not use AI to answer live Q&A;
- group submission workflows where one member uploads a shared artifact while other members acknowledge/mark completion rather than duplicate the upload;
- an assigned quiz whose Classroom card points to Google Forms and shows no due date;
- an external Turnitin essay requirement announced outside the formal Classwork card set, with AI-generated essays prohibited;
- longer projects containing peer evaluation, live presentation/defense, code/artifacts, and file-format requirements.

These observations support separating **artifact production** from **proof of participation/authorship**, **interactive assessment**, **collective authority**, and **transport/submission state**.

## 2. Primary platform evidence

| Source | Verified behavior relevant to the boundary |
|---|---|
| Google Classroom studentSubmissions.turnIn — https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/turnIn | A student may turn in their own submission, but the request must come from the Developer Console project whose OAuth client created the coursework or corresponding add-on attachment. This blocks a generic third-party student agent from using the REST method for ordinary teacher-created coursework. |
| Google Classroom manage coursework — https://developers.google.com/workspace/classroom/guides/manage-coursework | Explicit warning: student submissions may only be modified by the developer project that created the corresponding CourseWork; associatedWithDeveloper indicates modifiability. |
| Google Classroom reclaim — https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions/reclaim | Classroom has an unsubmit/reclaim state, but the same developer-project restriction applies. |
| Canvas Assignments API — https://canvas.instructure.com/doc/api/assignments.html | Assignment semantics distinguish online_quiz, on_paper, external_tool, online_upload, text, URL, media and annotation. Group assignments are first-class. |
| Canvas Submissions API — https://canvas.instructure.com/doc/api/submissions.html | An actively enrolled student can submit supported online assignment types through the API. This is materially more permissive than Classroom's generic write path. |
| Moodle 5.0 Assignment settings — https://docs.moodle.org/503/en/Assignment_settings | Group submission can require all members to submit/contribute before the assignment is classed as submitted. |
| Blackboard Ultra offline submissions — https://help.anthology.com/blackboard/student/en/assessments/submit-an-assessment.html | Offline assessment explicitly covers oral presentations, science projects, acting, in-person artwork, face-to-face team building, panels and debates; students are told there is no online submission. |
| Blackboard Ultra group assignments — https://help.anthology.com/blackboard/student/en/assessments/group-assignments.html | One member submits for the group; Blackboard shows an explicit confirmation that the student is submitting on the group's behalf, and the group cannot change the assignment after submission. |
| Microsoft Teams turn-in — https://support.microsoft.com/en-us/education/assignments/turn-in-an-assignment-in-microsoft-teams | For a group assignment, only one member needs to turn in. Teams also exposes undo/turn-in-again states where the educator permits them. |
| Microsoft Teams collaboration vs learning groups — https://support.microsoft.com/en-us/education/assignments/create-group-assignments-or-assign-to-individual-students | Collaboration groups share one submission; learning groups distribute resources but students submit individually. This shows “group” alone does not imply one authority model. |
| Google Classroom quiz assignments — https://support.google.com/edu/classroom/answer/9095575 | Classroom quizzes can be Google Forms, including locked mode on managed Chromebooks. The assessment interaction belongs in the quiz surface, not the file-submission surface. |
| Moodle Quiz activity — https://docs.moodle.org/en/Quiz_activity | Quiz attempts require a student action to “Submit all and finish”; quiz state is distinct from ordinary file assignment state. |
| Turnitin Handwritten Assignment submission — https://guides.turnitin.com/hc/en-us/articles/32832369553805-Submitting-to-a-Handwritten-Assignment | Students can upload a scanned handwritten PDF, preview it, and submit; resubmission depends on instructor settings. |
| Turnitin scan-to-PDF guidance — https://guides.turnitin.com/hc/en-us/articles/32832277214349-How-to-scan-your-Handwritten-Assignment-submission-to-a-PDF | Digital preparation such as photographing pages, combining them into one PDF, ordering pages and checking the file is explicitly part of the workflow while the underlying authored work remains handwritten. |

## 3. Agent/product implementation evidence

Two independently maintained Canvas MCP implementations already encode a stronger submission boundary than “the API allows it, therefore the agent should do it”:

- bruchris/canvas-lms-mcp — https://github.com/bruchris/canvas-lms-mcp — assignment submission tools are off by default; the README states submission can be irreversible/consume an attempt, marks the tools destructive, and calls for explicit confirmation.
- vishalsachdev/canvas-mcp — https://github.com/vishalsachdev/canvas-mcp/blob/main/AGENTS.md — student write tools default to absent; submit_assignment is a two-call preview then confirmation-token flow.

The Model Context Protocol's own tool-annotation discussion treats read-only/destructive/idempotent/open-world properties as risk vocabulary for client behavior, while warning that annotations are hints rather than safety guarantees: https://blog.modelcontextprotocol.io/posts/2026-03-16-tool-annotations/

This supports making confirmation policy depend on **runtime consequences** (irreversibility, attempt budget, collective effect), not merely on the verb “submit.”

## 4. Integrity/provenance evidence

- TEQSA student guidance: https://www.teqsa.gov.au/students/artificial-intelligence-advice-students — AI rules can vary by subject/task; students must follow the specific assessment rules.
- TEQSA/UQ assessment principles (updated 2026-03-19): https://www.teqsa.gov.au/guides-resources/protecting-academic-integrity/academic-integrity-toolkit/risks-academic-integrity-ai/principles-criteria-and-standards-assessment-gen-ai-use — distinguishes assessed learning outcomes from offloadable mechanics such as grammar/layout and emphasizes explicit expectations.
- C2PA Explainer 2.2: https://c2pa.org/specifications/specifications/2.2/explainer/Explainer.html — provenance can bind origin/edit history but cannot establish whether depicted content is true. Therefore a provenance badge or hash is not proof that a student attended an event.

## 5. Qualitative user reports (supporting, not representative)

- Recent professor discussion of photographed handwritten online work and AI concerns: https://www.reddit.com/r/Professors/comments/1ws0y38/handwritten_work_for_an_online_course/
- Recent student discussion of group-work coordination and last-minute quality/approval problems: https://www.reddit.com/r/gcu/comments/1wl709n/online_group_work/

These threads are anecdotal and were not used to estimate prevalence; they support the plausibility of burden and ambiguity already visible in the private seed and official platform models.

## 6. Derived design rule

Classify each required step on two independent axes:

1. **Evidence/learning ownership:** logistics-only; student-authored; physical-world evidence; live/interactive assessment.
2. **Authority/consequence:** individual/reversible; individual/attempt-limited or irreversible; collective/group-binding; external-system handoff.

Automation can proceed until either axis crosses a human boundary. After human input, the agent should resume automatically and verify the external state. A file existing locally, being uploaded, or having cryptographic provenance is never by itself sufficient to mark the academic obligation complete.

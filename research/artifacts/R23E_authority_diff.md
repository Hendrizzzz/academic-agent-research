# R23E Authority Diff — low-fidelity prototype

Purpose: show only **new authority**, not every routine read. This is an inspectable mockup, not an implemented browser UI.

```text
┌──────────────────────────────────────────────────────────────┐
│ WEEK SCAN · authority diff                                  │
│                                                              │
│ Already sealed                                               │
│ ✓ Course A / Classroom                  READ · this term      │
│ ✓ Teacher-linked Drive attachments      READ · this course    │
│                                                              │
│ NEW AUTHORITY                                                │
│ example-submission-site.edu/resource/guide                   │
│ Why: Teacher Stream post → “Case Guide”                      │
│ Action: READ only                                             │
│ Data leaving device: page text + downloaded file only         │
│ Expires: after fetch                                          │
│                                                              │
│ [ Allow once ] [ Allow for course ] [ Open manually ]        │
│                                                              │
│ BLOCKED AUTOMATICALLY                                        │
│ mail.google.com                                              │
│ Reason: link came from document body, not trusted LMS edge   │
│                                                              │
│ OPAQUE TRANSIT                                               │
│ accounts.google.com                                          │
│ Browser may authenticate; agent receives no page content.    │
└──────────────────────────────────────────────────────────────┘
```

## Interaction rules

1. Silence for reads already inside an unexpired course capability.
2. Prompt only when resource, action, destination, or lease expands.
3. Any WRITE/SUBMIT is a distinct capability even on an already-approved host.
4. Identity-provider pages may be transit-only: browser interaction is allowed but DOM, screenshots, accessibility text, and form values are not emitted to workers.
5. Links discovered inside downloaded/teacher documents enter **quarantine preview** first. The UI shows source document, final redirect destination, requested action, and whether authorship/provenance can be established.
6. “Open manually” never upgrades agent authority.
7. After a run, show a compact receipt: touched resources, blocked expansions, writes (if any), and data sent to each model/provider.

## Falsification task

Give students 12 mixed permission cards (direct teacher attachment, unrelated same-origin doc, SSO, external reading, submission page, student-comment link, malicious nested link). Compare this UI with a generic host-permission prompt. Measure correct READ/WRITE/data-destination comprehension, broad-grant rate, completion time, and abandonment. Reject the design if comprehension does not improve or if prompts materially reduce hidden-task recall.

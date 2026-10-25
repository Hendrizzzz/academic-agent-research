# NCL04 — Access-boundary evidence and protocol

Investigation date: 2026-10-25. **Source inspection only for Google/third-party documentation and the private historical reconnaissance. No school-account API tests, credential inspection, browser export, download, teacher interaction, or account edits were performed in this investigation.** The local fixture is synthetic, not a simulated live Drive server.

## Access-boundary diagram

```mermaid
flowchart LR
  S[Student authorizes each source] --> B[Signed-in school browser profile]
  B --> C[Classroom page and attachment link]
  C --> V[Browser Drive / document preview]
  S --> O[Separate connector OAuth identity + scopes]
  O --> A[Classroom API: post or work metadata]
  O --> D[Drive API: files.get / files.list]
  A -. "Metadata visibility ≠ file access" .-> D
  C --> L[File type / link key / owner policy]
  L -. "Must be handled explicitly" .-> D
  V -. "Browser success ≠ API access" .-> D
  D --> R{200 / 401 / 403 / 404?}
  R --> E[Per-source evidence receipt: verified, blocked, unknown]
```

**Independent boundaries:** (1) which Google principal is signed in to each browser window; (2) principal and authorized scopes behind each separate connector token; (3) Classroom student/course visibility; (4) Drive file ACL and link-specific resource key; (5) file/attachment type and supported export path; (6) Workspace admin third-party app policy. A browser URL parameter such as authuser=3 is a session-relative account selector, **not** proof that a separately connected OAuth application uses that principal.

## Read-only discrimination protocol (authorized dummy material first)

1. **Pick controlled samples.** With owner permission, use (A) a binary PDF attached to coursework, (B) a Google Docs-native attachment or shortcut, (C) an external link/Form; include one known-open and one known-denied *dummy* file. Do not put private school IDs, full Drive links, teacher names, user email addresses, keys, grade text, cookies, authorization headers or HARs in reports.
2. **Establish browser observation.** In a dedicated school browser profile, verify whether the *same* dummy link previews; separately note whether download is allowed. Record only a locally assigned case number, attachment type, browser preview yes/no, and local timestamp. Never export a locked-down document merely because a preview works.
3. **Verify identity parity.** Locally compare the browser's currently selected signed-in account against the identity *actually authorized to the connector*. Use a boolean match, not account names, in any report. If the connector cannot expose principal identity, log unknown; do not treat URL authuser=N as proof.
4. **Check consent and scopes.** Classroom course/assignment read access is not Drive file read access. For a legitimate OAuth test client, check only whether Drive metadata/read scope was granted and whether school admin policy permits that client. If a connector hides scopes or denies school identity, mark unknown/blocked rather than invent token powers.
5. **Inspect type first.** Classroom materials can be Drive files, links, Forms, YouTube and add-ons. An attachment pointer is not necessarily a Drive file ID; a Drive native Doc is not downloaded with files.get alt=media. For downloadable binary content use that endpoint; for Google Workspace-native content use files.export, subject to permission. A direct folder-child list is not a full list of course links.
6. **Probe files.get only with consent.** With an authorized *student* OAuth token and an opaque test ID, request minimal fields (for example id, mimeType, resourceKey, capabilities.canDownload), supporting all drives where relevant. Store HTTP class and normalized error reason only; redact raw response bodies. Test content retrieval only if ownership/permissions and download policy allow.
7. **Keep link-key provenance.** For controlled link-shared dummy files, compare equivalent requests with the documented X-Goog-Drive-Resource-Keys header vs without it. Never publish or log the real key. Note keys are not a universal fix: they cannot override direct file ACLs.
8. **Interpret results conservatively.** 401 -> token problem; 403 -> specific denial; 404 -> *either inaccessible or nonexistent*. Even same-principal/scope/known-key 404 cannot reveal deleted versus unshared without an owner-side check. Empty list and failed get are different observations.
9. **If API read remains blocked**, let student visit the authorized preview and manually capture permitted instructions or use a narrowly scoped, reviewed browser extension to create a local evidence note. Preserve the source as blocked for full-content verification; mark truncation or lazy-loaded parts incomplete. Never reuse browser cookies as a backdoor into an unapproved connector.
10. **Retest after changes:** identity switch, expired grant, school admin policy update, teacher file ACL change, revoked link-key, shared-drive move, or reattachment can change results. Each previously inaccessible source retains a last-checked timestamp and an explicit unknown status.

### Minimal output schema (safe to share)

```json
{
  "case": "SYNTHETIC_04",
  "browser_preview": true,
  "connector_http_class": 404,
  "same_principal": null,
  "drive_scope_ok": null,
  "file_type": "binary-pdf",
  "resource_key_present": null,
  "coverage": "blocked",
  "interpretation": "identity and scope unresolved; not evidence of absence"
}
```

No full URL, item ID, account name, OAuth token, resource key, cookie, browser HAR or file contents. If a source is unavailable, the student-facing message should be **“Attachment seen in Classroom; verification incomplete”**, not “file missing” or “nothing due.”

## Evidence ledger (accessed 2026-10-25)

| Evidence | Claim supported / limitation |
|---|---|
| Private [CLASSROOM_RECONNAISSANCE.md](../../context/CLASSROOM_RECONNAISSANCE.md), especially sections 2, 8–11 | On 2026-10-25, linked PDFs displayed through one signed-in browser profile while read-only connector metadata get returned 404; course folder direct-child lists returned empty. Causal mechanism untested. No individual teacher/student identifiers repeated. |
| [Google Drive: resolve errors](https://developers.google.com/workspace/drive/api/guides/handle-errors) | 404 notFound can mean inaccessible **or** does not exist; shared-drive supportsAllDrives is one documented remedy. |
| [Classroom: manage coursework](https://developers.google.com/workspace/classroom/guides/manage-coursework) and [student submissions](https://developers.google.com/workspace/classroom/reference/rest/v1/courses.courseWork.studentSubmissions) | Ability to read coursework/submission records does not imply file/attachment access; metadata can be partial for a requester. |
| [Google account selection](https://support.google.com/docs/answer/16722399?p=requesting_access) | Multi-account Google access can fail because the wrong account is active; switching to the authorized account is an ordinary user remedy. |
| [Drive: link-shared resource keys](https://developers.google.com/workspace/drive/api/guides/resource-keys) | New access to some link-shared files can require resource keys passed with the Drive request. |
| [Drive: files.get](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/get) and [search files](https://developers.google.com/workspace/drive/api/guides/search-files) | Metadata, binary media, Docs export paths differ; parents query lists direct children only; query pagination and incompleteSearch matter. |
| [Drive OAuth scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth) and [Classroom OAuth scopes](https://developers.google.com/workspace/classroom/guides/auth) | Two API products have separate authorization scope lists. |
| [Workspace school app restrictions](https://support.google.com/a/answer/7281227) | Organization admins can restrict third-party OAuth access. |
| [Classroom REST inventory](https://developers.google.com/workspace/classroom/reference/rest) | courses.posts has add-on methods, not a general student-visible Stream/comments list method as of this review. |
| [ClassFetch repository](https://github.com/DeeptejD/ClassFetch) and [Chrome Web Store listing](https://chromewebstore.google.com/detail/classfetch/dbjklefiffdfemplccpoenafhnpimjil) | Open-source browser downloader, updated Oct 2026; requires posts loaded into view and skips native Docs/Slides links. Not evaluated on student's account; third-party code must be audited before installation. |
| [Singularity CLI repository](https://github.com/amolvenkataraman/singularity) | Alternative export-oriented local downloader, advertises resumability and API credential setup; not tested here. |
| [Classroom export Help](https://support.google.com/edu/classroom/answer/10204459?hl=en) | Student export documented around student posts/submissions and associated information; school admins may limit exports; no guarantee of a full teacher-material inventory. |
| [Canvas Course Downloader](https://github.com/jasp-nerd/canvas-course-downloader) | Cross-LMS browser-assisted archival pattern; not proof of Canvas deployment compatibility or completeness. |

## Synthetic probe

Run locally from the repository root: `python3 research/artifacts/NCL04_access_probe.py`. Executed on 2026-10-25: 12/12 static triage expectations and four canary non-leak assertions passed; 0 network calls. **Not** an authentication, Google Drive behavior or end-to-end agent test. Fixture data never includes actual account identifiers.

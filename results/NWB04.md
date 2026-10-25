---
id: NWB04
status: done
investigated_at: 2026-10-25
---

# NWB04 — Google school-account identity boundaries

**Bottom line.** A Classroom attachment opening in a signed-in browser does **not** prove a separate API client can read it. Four independent gates determine access: browser account/profile, the school's administrator policies, client-specific OAuth scopes/consent, and the file's ACL. Start with **no-build school-account Gemini @Classroom** if enabled, plus a source-coverage checklist. A personal Gemini or ChatGPT Plus session does not inherit the school identity. [School access rules](https://support.google.com/edu/classroom/answer/11081157) · [Gemini prerequisites](https://support.google.com/gemini/answer/16865250).

**Evidence.** I directly read the private 359-line 2026-10-25 reconnaissance: selected Classroom-linked files opened in the authorized browser, while a separately connected Drive client could not fetch some IDs and showed empty direct-child course-folder listings. Stream-only instructions, PDF milestones and comments also mattered. This demonstrates a **channel discrepancy, not its cause**. Google confirms that coursework-read permission does not confer attachment-read permission, and a Drive 404 can mean nonexistent **or inaccessible**. Teachers can share attachments for viewing, collaborative editing or individual copies. [Coursework caveat](https://developers.google.com/workspace/classroom/guides/manage-coursework) · [Drive errors](https://developers.google.com/workspace/drive/api/guides/handle-errors) · [sharing modes](https://support.google.com/edu/classroom/answer/6020260).

**Threat/access diagram** — prove each branch separately:

~~~text
School-managed Google identity / SSO / administrator policy
  |-- Dedicated school browser profile --> Classroom + Drive UI
  |      \--> browser-visible Stream, files, some comments
  |-- Student OAuth client --> admin approval + consent + scopes
  |      |-- Classroom REST / MCP --> course role and feed permissions
  |      \-- Drive API --> separate scopes + file ACL/share state
  \-- Personal AI account --X--> no automatic school delegation
Local private coverage ledger <-- observed source receipts, never cookies
~~~

**Zero-spend fallback ladder.**
1. **No build:** eligible school-account Gemini @Classroom (admin-enabled, designated 18+, English, Keep Activity on), plus native Classwork, Stream, To-do and manual PDF/comment checks. Otherwise use only native pages and an offline checklist.
2. **Least-privilege API:** school-authorized read-only Classroom coursework, announcements and materials, then *independently* test Drive. Google's narrower drive.file scope grants selected/opened-with-app files (e.g., Google Picker), **not a passive full-course harvest**; drive.readonly is restricted. Never interpret an unvisited/blocked feed as empty. [Drive scope guide](https://developers.google.com/workspace/drive/api/guides/api-specific-auth).
3. **Gap-only browser witness:** with explicit permission, observe only accessible posts and linked materials inside a dedicated school profile; record account-channel alias, source time and uninspected/denied status. Do **not** collect credentials, export cookies or attach a debugger to a personal default profile. [Chrome profile limits](https://support.google.com/chrome/answer/2364824) · [Chrome 136 hardening](https://developer.chrome.com/blog/remote-debugging-port).
4. **Manual clip or permission request:** if OAuth is institution-blocked or sharing denied, request legitimate owner/admin approval or manually transfer only content the school allows. No circumvention.

**Real alternatives.** Google's [official Classroom remote MCP](https://developers.google.com/workspace/classroom/guides/mcp/configure-mcp-server) is a **Developer Preview** requiring preview membership, a Cloud project and OAuth—not confirmed student access. [Student-oriented read-only community MCP](https://github.com/SalShah20/classroom_mcp) is another candidate, not a proven school integration. A local browser overlay/discrepancy postcard may be simpler than a permanent autonomous dashboard. Other LMSs have their own institution permissions, not a reusable school-login bypass.

**What we didn't ask:** Which OAuth clients are school-approved? Is the student account designated under 18? Which account is default in mixed-profile tabs? Are local copies permitted? Can a file owner confirm existence without disclosing contents?

**What would change my recommendation:** If approved student OAuth retrieves representative Stream tasks, attached PDFs and all necessary updates consistently, skip browser automation. If native Gemini catches the hidden tasks, skip building.

**Next falsifiable test (not run):** on owned, authorized test files, contrast same-account browser, approved student API and Picker access under correct/wrong account, denied share, missing file and blocked OAuth client; log status and uncertainty without secrets. [Evidence and experiment protocol](./NWB04_evidence.md).

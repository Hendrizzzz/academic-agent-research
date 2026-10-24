# R10C — Artifacts release lane (inspectable low-fi UX proposal)

**Status:** design hypothesis; not implemented or user-tested. **Date:** 2026-10-25.
No new editor, academic text generator, or LMS submission capability is implied.

## Flow: format-first handoff

\`\`\`text
Task: [de-identified one-page essay]       Requirements scanned: 2/3 sources
                                            PDF attachment: NOT ACCESSIBLE
Teacher accepts: [DOCX] [PDF]     Editable citations? [Yes / No / Unknown]

Your source:  Google Doc (collaborative)     [Open original]
Export paths:
  ( ) Google Docs → PDF (preserves source as Google Doc)
  (•) Google Docs → DOCX (Zotero live citations: UNKNOWN)
  ( ) Pandoc + reference.docx → DOCX → LibreOffice PDF
  ( ) Quarto + Typst → PDF (no editable Word promise)

PRE-FLIGHT (checks have exact evidence links)
  ✓ Extension/MIME .docx and file opens as ZIP with word/document.xml
  ✓ Bibliography sentinels present in generated text
  ✓ No measured text spans outside page media box (not a visual guarantee)
  ? Teacher rubric hidden in missing PDF — HUMAN REVIEW NEEDED
  ? Word reflow — NOT TESTED
  ? Live Zotero fields after export — NOT TESTED
  ? PDF tagged reading order — NOT TESTED

[Preview final FILE bytes]   [Show change from source]   [Prepare release]
Release receipt: renderer/version · source version/hash · MIME · SHA-256
                 checked constraints · unchecked constraints · timestamp
[Submit externally?] NOT PART OF THIS PROTOTYPE
\`\`\`

**Accessibility:** every state uses text+icon, not color alone; grouped headings, keyboard sequence, focus indication, no auto-dismiss on warnings. Use visible “unchecked” rather than “failed”. Avoid "all good" if the PDF/Stream/rubric is unreadable.

**Consent/portability:** no access to private school accounts; student controls editor and export; receipt can be local JSON beside output; no source text goes to external scrapers. Retain the editor-native source plus exported immutable release, not a single dubious canonical DOCX.

## Three timed evaluation tasks (proposed, not tested)

1. Find which of two exports is actually editable, without being told the correct answer.
2. Explain why “citations visible” is not “citations remain linked” after Google Docs ↔ Word transfer.
3. Find the undiscovered rubric source and decline a premature “ready” mark.

Against: Google Docs + Zotero manual export, plain Quarto, and this release lane. Record task completion, missed defects, confusion and elapsed time; screen-reader interaction is a separate required evaluation.

---
id: NWB05
status: done
investigated_at: 2026-10-25
---

# NWB05 — PDF, DOCX, image and video parsing quality

## Finding

**Use structured LMS fields and native authenticated viewers first, then a small local, native-first parsing fallback—not an autonomous multimodal app.** Route selectable PDFs to text/layout extraction; scanned pages and images to selective OCR; DOCX through ordered paragraphs **and tables**; and videos through sampled frames **plus captions and, if justified, local speech transcription**. Output each requirement with source file, page/frame/time, version and confidence. Mark an inaccessible attachment **unread**, never “no tasks found.” The private 2026-10-25 student reconnaissance supplies a plausible test seed—Stream-only work, milestones in PDFs, and Word deliverables—but not population-wide incidence.

## Executed synthetic experiment

Created seven wholly invented files: **three PDFs** (selectable, scanned, obsolete-versus-revised date), **one table-bearing DOCX, two PNGs** (clear/skewed), **one MP4** (two changing slides plus subtitle). Annotated **21 positive** `Due`/`Submit`/`Rubric`/`Constraint` key-value facts and **one obsolete date** as a negative. Ran local, actual extraction; exact normalized cue matching produced:

| Extractor | TP | FP | FN | Cue precision | Cue recall |
|---|---:|---:|---:|---:|---:|
| Text-only (PDF text; DOCX paragraphs) | 8 | 1 | 13 | 88.9% | 38.1% |
| Routed (PDF/OCR; DOCX tables; image OCR; video frames/captions) | 20 | 1 | 1 | 95.2% | 95.2% |

**Failures matter more than the headline:** routed OCR missed the skewed image's due date and extracted **both** old and new PDF deadlines. Detect contradictions and **abstain from authoritative deadline updates** until source authority/version is settled. This is a **restricted, hand-authored seven-file regression probe**, not a general extraction benchmark, semantic rubric score, or proof of correct due-date selection. Speech, real files, browser-native viewer behavior, multilingual OCR, timing, comments/revisions and model parsing were **not tested**.

## Competing solutions and consequence

The **no-build** option—use Classroom/Drive viewers plus a short manual cross-check—wins on installation and maintenance, but not on reliably revealing unseen media. [Docling](https://docling.ai/) (MIT, local-capable) could replace the custom parser for difficult layout; [MinerU](https://github.com/opendatalab/MinerU) is a heavier alternative with a custom license. Neither was installed/tested. [MarkItDown](https://github.com/microsoft/markitdown) is a lightweight converter, but its built-in pathway lacks video parsing and the documented Azure video option is **billable**. Local [Whisper](https://github.com/openai/whisper) is an untested audio extension. Prefer extracting LMS-native rubric data (e.g., [Canvas](https://developerdocs.instructure.com/services/canvas/resources/rubrics)) before reconstructing one from pixels.

The student-facing design should disclose **“PDF read, OCR attempted, video captions read, speech unchecked”** with tap-through evidence—not show an unsupported green completion badge. A [Canvas user report](https://www.reddit.com/r/college/comments/1ilswjl) describes a due date hidden in assignment text; it is anecdotal, not representative.

**What we didn't ask:** How many deadlines exist only in speech, figures, DOCX comments/track changes or teacher edits? Are downloads and retention authorized? Which source controls if a file and LMS disagree?

**What would change my recommendation:** A consented benchmark demonstrating better *correct-decision* recall and lower maintenance for Docling, native viewers or manual scanning. **Next test:** 30 independently labeled mixed-channel cases, including 10 superseded/conflicting dates and audio-only rules. Record recall, precision, false authoritative deadlines, abstentions, setup time and p95 latency; require **zero false authoritative deadlines** before auto-updating tasks.

## Sources and reproducibility

Official limitations: [PyMuPDF reading order](https://pymupdf.readthedocs.io/en/latest/faq/index.html); [pypdf scan limitations](https://pypdf.readthedocs.io/en/stable/user/extract-text.html); [python-docx content order](https://python-docx.readthedocs.io/en/latest/api/document.html); [Tesseract image quality](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html). Executed files: `research/artifacts/NWB05_fixture_probe.py` (regenerates media without internet), `research/artifacts/NWB05_ground_truth.json`, `research/artifacts/NWB05_metrics.json`. Dependencies: Python packages PyMuPDF 1.26.7, python-docx 1.2.0, Pillow 12.3.0, pytesseract 0.3.13, OpenCV 4.13, ReportLab 4.4.9; system Tesseract 5.5 and FFmpeg 7.1.5. No school accounts, submissions, hosted models or AI APIs touched.
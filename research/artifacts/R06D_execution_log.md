# R06D synthetic retrieval fixture — execution log

**Executed:** 2026-10-25 10:30:43 Asia/Manila (02:30:43 UTC)  
**Mode:** local, synthetic, anonymized, read-only. No school content was modified and no OCR was run.

## Environment

- Python 3.13.5
- python-docx 1.2.0
- python-pptx 1.0.2
- PyMuPDF 1.26.7
- reportlab 4.4.9
- beautifulsoup4 4.14.3
- Pillow 12.3.0

## Reproduction

Run:

```bash
python research/artifacts/R06D_retrieval_fixture.py
```

The generator creates `research/artifacts/r06d_fixture_generated/`, including the PDF/DOCX/PPTX/HTML/version fixtures and `execution_log.json`.

## Fixture

Thirteen current critical facts were deliberately distributed across: a digital PDF; DOCX table; PPTX visible text + speaker notes; HTML form-control attributes; an image-only scanned PDF; and two versions of one logical guide. The baseline reads PDF text, DOCX paragraphs, PPTX visible shapes and HTML text nodes, with no source/version state. The evidence-aware extractor additionally reads DOCX tables, PPTX notes and form controls, treats an image-only PDF as blocked rather than empty, and resolves the current guide from an explicit version manifest while retaining the conflict.

## Result

| Metric | Flat baseline | Evidence-aware, no OCR |
|---|---:|---:|
| Critical facts recovered | 4 / 13 | 11 / 13 |
| Exact-match extraction coverage | 30.8% | 84.6% |
| Whole sources silently missed | 3 | 0 |
| Image-only PDF | silently empty | `blocked_needs_ocr` |
| Old/new guide conflict | both tokens present; unresolved | conflict detected; newer guide selected |

Baseline missed all facts in `rubric.docx`, `external_form.html`, and `scanned_appendix.pdf`. The evidence-aware pass still did **not** recover the two scan facts because OCR/vision was intentionally excluded; it surfaced the source as incomplete instead.

## Interpretation and boundary

This is an extraction-coverage experiment, not a semantic-QA or LLM benchmark. The percentages must not be generalized to real courses. The reproducible finding is narrower: a plausible flat-text ingestion strategy can silently turn supported source types into empty evidence, whereas format-aware extraction plus explicit source state can convert those failures into recovered facts or visible incompleteness. The next test should blind both pipelines against consented/teacher-owned real attachments and measure *critical requirement recall, silent-source omissions, wrong-version decisions and conflict detection*, not generic retrieval precision alone.

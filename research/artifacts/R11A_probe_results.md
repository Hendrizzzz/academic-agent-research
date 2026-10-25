# R11A executable probe log — 2026-10-25

## Environment and scope
Local synthetic-only experiment. Python 3, **python-pptx 1.0.2**, Pillow; LibreOffice headless (installed); `pdfinfo`, `pdftoppm`. No school account, live PPT/Google Slides application, paid service, or proprietary template was used. The checked-in `R11A_native_pptx_probe.py` reproduces the shape/alt/notes structural checks. This is not an end-to-end edit session in Microsoft PowerPoint.

## Reproduce
```bash
python research/artifacts/R11A_native_pptx_probe.py /tmp/r11a
libreoffice -env:UserInstallation=file:///tmp/r11a-profile --headless --convert-to pdf --outdir /tmp/r11a /tmp/r11a/native.pptx
mkdir -p /tmp/r11a/roundtrip
libreoffice -env:UserInstallation=file:///tmp/r11a-profile-2 --headless --convert-to pptx --outdir /tmp/r11a/roundtrip /tmp/r11a/native.pptx
pdfinfo /tmp/r11a/native.pdf | grep Pages
```

## Observations (actual 2026-10-25 run)
| Synthetic fixture | slides | native editable text-bearing shapes | slides with speaker notes | picture alt-quality flag | off-slide flag | valid ZIP CRC |
|---|---:|---:|---:|---|---|---|
| native.pptx | 2 | 6 | 2 | none | none | yes |
| flattened.pptx | 1 | 0 | 0 | filename-only image description (quality insufficient; simple checker only checks known fixture name) | none | yes |
| defective.pptx | 1 | 1 | 0 | 1 misleading filename-only alt description | 1 text box | yes |

**LibreOffice round-trip:** native source and re-export had 2 slides, 6 native text-bearing shapes, 2 notes-bearing slides, and identical semantic picture description; both ZIP CRC checks passed. Source was 35,886 bytes; re-export 35,410 bytes. PDF export yielded 2 pages. At 1100×619-pixel rasterization, mean per-channel absolute difference for round-trip vs source PDF render was ~[0.147, 0.126, 0.144] pixel-value units on slide 1 and ~[0.031, 0.027, 0.027] on slide 2; *not* a PowerPoint-compatibility result. Visual inspection of slide 1 in LibreOffice render found no obvious clipping. No deterministic human design-quality score was produced.

**Anomaly:** In python-pptx 1.0.2, `add_picture()` wrote `descr="synthetic-bars.png"` even without author-supplied alt. The first checker falsely treated the nonempty filename as adequate; test failed as intended; checker was corrected to reject this exact filename. General filename/AI-generated-alternative-text detection and actual screen-reader judgment still require work.

## Interpretation and blind spots
The artifact verifies manipulable OOXML text elements and notes storage, **not** editing usability in the intended PowerPoint/Google Slides app, screen-reader experience, exported print notes, typography across machines, equation/chart/animation fidelity, or image licensing. The current checker only catches geometry outside slide bounds; it does **not** reliably detect text overflow, collision, poor reading order, contrast, bad citations, or misleading chart data. The synthetic control uses intentionally simple visual content and must not be described as a quality benchmark.

## Next blinded acceptance trial
Generate the same 8–12-slide anonymized team brief using (A) native PPTX, (B) Slides API or manual Google Slides, (C) no-build Gamma/Marp. Lock one rubric before rendering; verify actual editing in PowerPoint and Google Slides, speaker notes, slide citations, meaningful alt, screen-reader order, font substitution and chart semantics. Capture screenshot diffs and count repairs and student edits needed. Include at least one Stream-only requirement and PDF milestone from the de-identified Classroom fixture. No automatic submission.

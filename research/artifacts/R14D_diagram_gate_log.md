# R14D diagram-contract execution log

Date: 2026-10-25

Environment: python=3.13.5, graphviz=dot - graphviz version 2.42.4 (0), pydot=4.0.1, cairosvg=2.8.2

Summary: `{"fixtures":4,"source_trials":24,"valid_exact_passed":4,"invalid_mutations_rejected":20,"invalid_mutations_total":20,"rendered_svg_label_checks_passed":4,"tampered_svg_rejected":4,"raster_outputs_fail_closed_unverified":4}`

| fixture | trial | expected valid | gate valid | reason |
|---|---|---:|---:|---|
| milestones | exact | true | true | ok |
| milestones | missing_node | false | false | node_or_label_mismatch |
| milestones | wrong_label | false | false | node_or_label_mismatch |
| milestones | reversed_edge | false | false | edge_mismatch |
| milestones | extra_edge | false | false | edge_mismatch |
| milestones | malformed | false | false | parse_error:ValueError |
| analysis | exact | true | true | ok |
| analysis | missing_node | false | false | node_or_label_mismatch |
| analysis | wrong_label | false | false | node_or_label_mismatch |
| analysis | reversed_edge | false | false | edge_mismatch |
| analysis | extra_edge | false | false | edge_mismatch |
| analysis | malformed | false | false | parse_error:ValueError |
| citation | exact | true | true | ok |
| citation | missing_node | false | false | node_or_label_mismatch |
| citation | wrong_label | false | false | node_or_label_mismatch |
| citation | reversed_edge | false | false | edge_mismatch |
| citation | extra_edge | false | false | edge_mismatch |
| citation | malformed | false | false | parse_error:ValueError |
| feedback | exact | true | true | ok |
| feedback | missing_node | false | false | node_or_label_mismatch |
| feedback | wrong_label | false | false | node_or_label_mismatch |
| feedback | reversed_edge | false | false | edge_mismatch |
| feedback | extra_edge | false | false | edge_mismatch |
| feedback | malformed | false | false | parse_error:ValueError |

Post-render checks on the four exact cases: SVG required-label check 4/4 pass; one-label SVG tamper 4/4 rejected; rasterized PNG 4/4 classified `unverified_raster` because no native text/title/description metadata was present. This does **not** prove raster semantics are wrong; it proves this deterministic gate cannot establish them without OCR/VLM/human review.

## Interpretation limits

This was a local synthetic verification experiment, not a provider image-quality benchmark. The source contract is known exactly, so deterministic checks are possible. The PNG test intentionally asks whether semantics remain mechanically inspectable after rasterization; it does not measure pixel-level image quality. No private school content was used.

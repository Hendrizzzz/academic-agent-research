# NIN11 Open Coursework Bundle (OCB) prototype

This is a deliberately small, read-only migration experiment for a **student-owned active-work archive**, not a new LMS. It uses only the Python standard library and does not contact an LMS, execute LTI links, upload work, or fetch remote content.

## Format sketch (`OCB 0.1`)

A bundle is an ordinary directory (optionally ZIP it for transfer):

- `bundle.json` — format/version, creation time, object count, and SHA-256 inventory of raw source snapshots.
- `objects.ndjson` — provider-neutral object graph. Initial types: `course`, `assignment`, `submission`, `resource`. Relationships use stable `urn:ocb:*` IDs derived from provider + source type + source ID; no global student identifier is required.
- `calendar.ics` — RFC 5545 `VTODO` projection for dated assignments so generic calendar/task software can consume deadlines even if it knows nothing about OCB.
- `migration-receipt.json` — imported counts, remote material not fetched, warnings, and **explicit losses**. A migration is not allowed to imply completeness merely because it exited successfully.
- `raw/` — original source package/snapshot retained byte-for-byte with hashes. Unknown fields therefore remain recoverable by future adapters rather than being destroyed by today’s schema.

Every content object can carry `source` provenance and a conservative `rights` field. Possession does not imply redistribution permission.

## Prototype adapters

`canvas-json` consumes the included **synthetic** JSON fixture shaped like documented Canvas course/assignment/submission fields. `imscc` consumes an IMS Common Cartridge ZIP/`.imscc` or unpacked directory, reads `imsmanifest.xml`, preserves resource metadata, and records the known absence of student interaction state as a migration loss.

```bash
python migrate.py canvas-json fixtures/canvas_api_fixture.json /tmp/ocb-canvas
python migrate.py imscc course.imscc /tmp/ocb-imscc
python -m unittest discover -s tests -v
```

## Tested locally on 2026-10-25

`python -m unittest discover -s tests -v` → **3 tests passed**. The tests verify: Canvas-shaped student submission state survives; dated assignments project to completed/open `VTODO`s; Common Cartridge migration emits a loss receipt instead of silently claiming full fidelity; IDs are stable and provider-scoped; bundle hashes/relations validate.

This is not evidence that any real school account permits export or API access. The fixtures are synthetic and the IMSCC fixture is minimal; interoperability across real vendor packages remains a falsifiable next test.

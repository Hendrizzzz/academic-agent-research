# Run logs for two GPT-6 Luna operators

Only operator 1 edits `lane-1.md` and `failures-lane-1.csv`. Only operator 2 edits `lane-2.md` and `failures-lane-2.csv`. Never force push, overwrite research reports, or copy private account details into logs. `tools/check.mjs` is the mechanical result verifier; `tools/next.mjs` selects eligible IDs.
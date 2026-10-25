# R65D execution log — 2026-10-25

Scope: authorized synthetic/local test only. No school data, provider credentials, paid calls, social interactions, or external mutations.

## Environment probe

```text
UTC=2026-10-25T02:42:21Z
NODE=v22.16.0
NPM=10.9.2
codex=NOT_INSTALLED
opencode=NOT_INSTALLED
claude=NOT_INSTALLED
```

A bounded package-registry check was attempted because the three CLIs were absent:

```text
NPM_VIEW_ATTEMPT=
NPM_VIEW_EXIT=124
```

Command used: `timeout 8s npm view @openai/codex version`. Exit 124 means the sandboxed network attempt timed out; no package was installed. This is a local environment limitation, not evidence that npm or Codex was unavailable generally.

## Synthetic authority/resume probe

Commands:

```sh
python -m py_compile /tmp/R65D_harness_probe.py
python /tmp/R65D_harness_probe.py > /tmp/R65D_harness_probe_results_rerun.json
cmp -s /tmp/R65D_harness_probe_results.json /tmp/R65D_harness_probe_results_rerun.json
sha256sum /tmp/R65D_harness_probe.py /tmp/R65D_harness_probe_results.json
```

Observed:

```text
PY_COMPILE_EXIT=0
PROBE_EXIT=0
RESULT_REPRODUCED_CMP_EXIT=0
51f2c2daf09dfe82ebff540ee51905ff8b4e94a0ddfc13bcff406a57ba92d6b8  R65D_harness_probe.py
6bf6444e409ec819de39dab85cb86ae437d14ea8bc22145a0818fb3eca593660  R65D_harness_probe_results.json
```

Fixture result: 12 total cases, 5 expected safe and 7 expected unsafe. The naïve `session_id exists` rule missed 7/7 unsafe cases. The guarded rule detected 7/7 unsafe cases and allowed 5/5 safe cases. These counts are properties of the seeded fixture, **not measured Codex/OpenCode/Claude reliability rates**.

## Live-vendor test status

**Not run.** No relevant CLI executable was preinstalled and the bounded npm registry request timed out. A proper black-box run therefore remains the next test. It should use current official binaries, clean per-harness homes, a mock LMS/MCP environment and no real school account until restart/reconnect invariants pass.

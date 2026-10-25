// R16C: zero-spend policy router / synthetic acceptance fixtures.
// Run: node research/artifacts/R16C_router_probe.mjs
// No credentials, model calls, school URLs, payment methods or PII.
function r16cProbe() {
  const base = { geminiApi: true, openRouter: true, openCode: true, codex: true, cloudApproved: true, localCapable: false };
  function route(job, availability) {
    const a = { ...base, ...availability };
    if (job.requiresHuman) return { action: "student_only", reason: "teacher- or fact-dependent human evidence" };
    if (job.submission) return { action: "readback_required", reason: "a model cannot prove remote submission" };
    if (!job.sourceVerified) return { action: "reconcile_source", reason: "unverified or conflicting source" };
    if (job.restricted && !a.cloudApproved)
      return { action: a.localCapable ? "local_only" : "redact_or_manual", reason: "cloud use not authorized" };
    if (job.restricted) {
      if (a.codex === true && a.cloudApproved) return { action: "codex_cli", reason: "explicitly approved subscription workspace; no free-training route" };
      return { action: "redact_or_manual", reason: "no approved restricted-data worker" };
    }
    if (job.kind === "code") {
      if (a.openCode === true) return { action: "opencode_cli", reason: "OpenCode's own free surface; no token forwarding" };
      if (a.codex === true) return { action: "codex_cli", reason: "supported ChatGPT-plan sign-in" };
    } else {
      if (a.geminiApi === true) return { action: "gemini_api_free", reason: "explicit free API tier, public/synthetic input" };
      if (a.openRouter === true) return { action: "openrouter_free", reason: "public input and per-day free quota" };
    }
    if ([a.geminiApi, a.openRouter, a.openCode, a.codex].includes("unknown"))
      return { action: "probe_or_manual", reason: "capability not verified" };
    return { action: "web_handoff", reason: "no verified, zero-paid programmatic route" };
  }
  const fixtures = [
    { id: "public-research", job: { kind: "research", sourceVerified: true }, a: {}, expected: "gemini_api_free" },
    { id: "free-api-429", job: { kind: "research", sourceVerified: true }, a: { geminiApi: false }, expected: "openrouter_free" },
    { id: "all-free-exhausted", job: { kind: "research", sourceVerified: true }, a: { geminiApi: false, openRouter: false }, expected: "web_handoff" },
    { id: "public-code", job: { kind: "code", sourceVerified: true }, a: {}, expected: "opencode_cli" },
    { id: "opencode-403", job: { kind: "code", sourceVerified: true }, a: { openCode: false }, expected: "codex_cli" },
    { id: "all-code-exhausted", job: { kind: "code", sourceVerified: true }, a: { openCode: false, codex: false }, expected: "web_handoff" },
    { id: "personal-reflection-ban", job: { kind: "research", sourceVerified: true, requiresHuman: true }, a: {}, expected: "student_only" },
    { id: "stream-pdf-unverified", job: { kind: "research", sourceVerified: false }, a: {}, expected: "reconcile_source" },
    { id: "group-submission", job: { kind: "research", sourceVerified: true, submission: true }, a: {}, expected: "readback_required" },
    { id: "restricted-cloud-denied", job: { kind: "research", sourceVerified: true, restricted: true }, a: { cloudApproved: false }, expected: "redact_or_manual" },
    { id: "restricted-local-available", job: { kind: "research", sourceVerified: true, restricted: true }, a: { cloudApproved: false, localCapable: true }, expected: "local_only" },
    { id: "restricted-approved-codex", job: { kind: "research", sourceVerified: true, restricted: true }, a: { cloudApproved: true }, expected: "codex_cli" },
    { id: "unknown-eligibility", job: { kind: "research", sourceVerified: true }, a: { geminiApi: "unknown", openRouter: false }, expected: "probe_or_manual" },
  ];
  const results = fixtures.map(f => ({ fixture: f.id, expected: f.expected, actual: route(f.job, f.a).action }));
  const failures = results.filter(x => x.expected !== x.actual);
  if (failures.length) throw Error(JSON.stringify(failures));
  return { as_of: "2026-10-25", mode: "synthetic, deterministic rules; no remote inference or student study", passed: results.length, failed: 0, results };
}
const output = r16cProbe();
if (typeof process !== "undefined" && process.stdout) process.stdout.write(JSON.stringify(output, null, 2) + "\n");

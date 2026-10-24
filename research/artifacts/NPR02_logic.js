/* NPR02 synthetic-only logic; no network and no LMS integration. */
(function (root) {
  "use strict";
  function verdict(expectedSources, observations, tasks) {
    const gaps = expectedSources.filter((id) =>
      !observations[id] || observations[id].state !== "checked"
    );
    const unresolved = tasks.filter((t) => t.status !== "done" && t.status !== "submitted");
    const unverified = tasks.filter((t) => t.status === "submitted" && !t.readBackReceipt);
    if (gaps.length) return { safe: false, label: "Coverage incomplete", gaps, unresolved: unresolved.length, unverified: unverified.length };
    if (unverified.length) return { safe: false, label: "Submission unverified", gaps, unresolved: unresolved.length, unverified: unverified.length };
    if (unresolved.length) return { safe: false, label: "Work needs attention", gaps, unresolved: unresolved.length, unverified: unverified.length };
    return { safe: true, label: "No open items within checked sources", gaps: [], unresolved: 0, unverified: 0 };
  }
  const api = Object.freeze({ verdict });
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.NPR02 = api;
})(typeof globalThis !== "undefined" ? globalThis : this);

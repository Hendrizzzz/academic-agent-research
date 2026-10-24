// Run: node research/artifacts/NPR02_logic.test.cjs
const assert = require("node:assert/strict");
const { verdict } = require("./NPR02_logic.js");
const expected = ["classwork", "stream", "attachments", "external"];
const checked = Object.fromEntries(expected.map(id => [id, {state: "checked"}]));
const cases = [
  ["empty-but-partial-is-NOT-clear", {classwork:{state:"checked"},stream:{state:"checked"}}, [], false, "Coverage incomplete"],
  ["unread-pdf-is-NOT-clear", {...checked,attachments:{state:"blocked"}}, [], false, "Coverage incomplete"],
  ["partial-scroll-is-NOT-clear", {...checked,stream:{state:"partial"}}, [], false, "Coverage incomplete"],
  ["pending-personal-work-is-NOT-clear", checked, [{status:"open"}], false, "Work needs attention"],
  ["clicked-submit-without-readback-is-NOT-clear", checked, [{status:"submitted",readBackReceipt:false}], false, "Submission unverified"],
  ["verified-submitted-is-clear", checked, [{status:"submitted",readBackReceipt:true}], true, "No open items within checked sources"],
  ["completed-local-work-is-clear", checked, [{status:"done"}], true, "No open items within checked sources"],
];
for (const [name, sources, tasks, expectedSafe, expectedLabel] of cases) {
  const actual = verdict(expected, sources, tasks);
  assert.equal(actual.safe, expectedSafe, name);
  assert.equal(actual.label, expectedLabel, name);
  console.log("PASS " + name);
}
console.log(cases.length + " synthetic logic tests passed; NOT an LMS or browser integration test.");

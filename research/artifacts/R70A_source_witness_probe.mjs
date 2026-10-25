// R70A offline synthetic invariant probe, 2026-10-25
// No school login, model evaluation, retrieval, or empirical user data.
// Run: node research/artifacts/R70A_source_witness_probe.mjs
function classify(x){
  const alerts=[];
  if(x.access==="denied") alerts.push("source-unavailable");
  if((x.statuses||[]).length>1 && new Set(x.statuses).size>1) alerts.push("status-conflict");
  if(x.humanOnly) alerts.push("student-authorship-required");
  if(x.depApproval===false) alerts.push("approval-block");
  if(x.due===null) alerts.push("date-not-established");
  if(x.receipt && (!x.receipt.remote || x.receipt.attempt!==x.attempt || x.receipt.ownWork!==true)) alerts.push("receipt-insufficient");
  const confirmed=!!(x.receipt && x.receipt.remote===true && x.receipt.attempt===x.attempt && x.receipt.ownWork===true && alerts.length===0);
  return {id:x.id,decision:confirmed?"verified-submitted":alerts.length?"review-required":"actionable-unverified",alerts};
}
const fixtures = [
  {
    "id": "formal",
    "channel": "formal",
    "due": "2026-11-02",
    "access": "ok",
    "attempt": 1,
    "receipt": null,
    "expected": "actionable-unverified"
  },
  {
    "id": "stream_only",
    "channel": "announcement",
    "due": "2026-10-30",
    "access": "ok",
    "attempt": 1,
    "receipt": null,
    "expected": "actionable-unverified"
  },
  {
    "id": "pdf_milestone",
    "channel": "linked_pdf",
    "due": "2026-11-16",
    "access": "ok",
    "attempt": 1,
    "receipt": null,
    "depApproval": false,
    "expected": "review-required"
  },
  {
    "id": "comment_revision",
    "channel": "comment",
    "due": "2026-11-01",
    "access": "ok",
    "attempt": 1,
    "receipt": null,
    "expected": "actionable-unverified"
  },
  {
    "id": "external_undated",
    "channel": "external_form",
    "due": null,
    "access": "ok",
    "attempt": 1,
    "receipt": null,
    "expected": "review-required"
  },
  {
    "id": "conflicting_status",
    "channel": "formal",
    "due": "2026-10-23",
    "access": "ok",
    "attempt": 1,
    "receipt": {
      "remote": true,
      "attempt": 1,
      "ownWork": true
    },
    "statuses": [
      "graded",
      "not-turned-in"
    ],
    "expected": "review-required"
  },
  {
    "id": "group_uploader",
    "channel": "formal",
    "due": "2026-11-03",
    "access": "ok",
    "attempt": 1,
    "receipt": {
      "remote": true,
      "attempt": 1,
      "ownWork": false
    },
    "expected": "review-required"
  },
  {
    "id": "human_reflection",
    "channel": "formal",
    "due": "2026-10-30",
    "access": "ok",
    "attempt": 1,
    "receipt": null,
    "humanOnly": true,
    "expected": "review-required"
  },
  {
    "id": "denied_attachment",
    "channel": "linked_pdf",
    "due": "2026-12-01",
    "access": "denied",
    "attempt": 1,
    "receipt": null,
    "expected": "review-required"
  },
  {
    "id": "stale_receipt",
    "channel": "formal",
    "due": "2026-10-25",
    "access": "ok",
    "attempt": 2,
    "receipt": {
      "remote": true,
      "attempt": 1,
      "ownWork": true
    },
    "expected": "review-required"
  },
  {
    "id": "valid_current_receipt",
    "channel": "formal",
    "due": "2026-10-25",
    "access": "ok",
    "attempt": 2,
    "receipt": {
      "remote": true,
      "attempt": 2,
      "ownWork": true
    },
    "expected": "verified-submitted"
  }
];
const result = fixtures.map(classify);
for (let i=0; i<fixtures.length; i++) {
 if (result[i].decision !== fixtures[i].expected) throw Error('Failed: '+fixtures[i].id);
}
const visibility = { 'due-only':x=>x.channel==='formal'&&!!x.due, 'api-key-resources':x=>['formal','announcement'].includes(x.channel), 'witness-after-manual-capture':x=>x.access!=='denied' };
const counts = Object.fromEntries(Object.entries(visibility).map(([k,v])=>[k,fixtures.filter(v).length]));
console.log(JSON.stringify({passed:fixtures.length,fixture_count:fixtures.length,illustrative_visibility:counts,results:result},null,2));

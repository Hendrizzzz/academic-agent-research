// R03D anonymized, synthetic submission-status decision probe.
// No credentials, network calls, student data, or LMS writes.
// Run: node research/artifacts/R03D_submission_truth_probe.js
"use strict";
const A="task-A", U="student-A";
function receiptMatches(r, x, forGroup=false) {
  return !!r && r.verifiedAtSource === true && r.assignmentId === x.assignmentId &&
    r.superseded !== true && (forGroup
      ? !!x.group && r.groupId === x.group.groupId && x.group.membershipVerified === true
      : r.actorUserId === U);
}
function reconcile(x) {
  const flags=[];
  if (x.todo === "Not turned in" && ["TURNED_IN","GRADED","RETURNED"].includes(x.state))
    flags.push("summary_detail_conflict");
  if (x.receipt && !receiptMatches(x.receipt,x,false) &&
      !receiptMatches(x.receipt,x,true)) flags.push("unverified_or_mismatched_receipt");
  if (x.readbackError) return {status:"blocked_unknown", flags};
  if (x.state === "RECLAIMED") return {status:"reclaimed_not_submitted", flags};
  if (x.state === "RETURNED" && x.revisionRequired) return {status:"resubmission_needed", flags};
  if (x.state === "RETURNED") return {status:"returned_review", flags};
  if (x.closed && !["TURNED_IN","GRADED"].includes(x.state))
    return {status:"closed_unsubmitted", flags};
  if (x.externalRequired) {
    return {status:receiptMatches(x.externalReceipt,x,false)
      ? "external_receipt_seen" : "external_unverified", flags};
  }
  if (x.group) {
    const evidence=receiptMatches(x.groupReceipt,x,true);
    if (x.group.policy === "all_members" && !x.group.allMembersConfirmed)
      return {status:"group_waiting_members",flags};
    if (x.group.policy === "manual_one_uploader")
      return {status:evidence && x.state==="TURNED_IN"
        ? "group_upload_and_self_ack_seen" : "group_upload_unverified",flags};
    return {status:evidence ? "group_receipt_seen" : "group_upload_unverified",flags};
  }
  if (receiptMatches(x.receipt,x,false)) return {status:"receipt_verified",flags};
  if (x.state === "TURNED_IN") return {status:x.files > 0
    ? "platform_turnin_seen" : "platform_ack_only",flags};
  if (x.state === "GRADED" || x.grade !== undefined)
    return {status:"graded_without_submission_receipt",flags};
  if (x.files > 0) return {status:"draft_only",flags};
  return {status:"not_submitted_observed",flags};
}
const exactReceipt={verifiedAtSource:true,assignmentId:A,actorUserId:U,attempt:1};
const groupReceipt={verifiedAtSource:true,assignmentId:A,groupId:"synthetic-team-1",attempt:1};
const group={policy:"manual_one_uploader",groupId:"synthetic-team-1",membershipVerified:true};
const tests=[
  ["own file + Classroom turn-in",{state:"TURNED_IN",files:1},"platform_turnin_seen"],
  ["mark done, no attachment",{state:"TURNED_IN",files:0},"platform_ack_only"],
  ["manual teammate claim only",{state:"TURNED_IN",files:0,group,teammateSaysUploaded:true},"group_upload_unverified"],
  ["manual teammate remote evidence + own ack",{state:"TURNED_IN",group,groupReceipt},"group_upload_and_self_ack_seen"],
  ["graded detail vs To-do discrepancy",{state:"GRADED",grade:68,todo:"Not turned in"},"graded_without_submission_receipt"],
  ["grade entered without turn-in",{state:"CREATED",grade:52},"graded_without_submission_receipt"],
  ["file uploaded but no turn-in",{state:"CREATED",files:1},"draft_only"],
  ["closed, still unsubmitted",{state:"CREATED",closed:true},"closed_unsubmitted"],
  ["unsubmit after old valid receipt",{state:"RECLAIMED",receipt:{...exactReceipt,superseded:true}},"reclaimed_not_submitted"],
  ["returned for required revision",{state:"RETURNED",revisionRequired:true},"resubmission_needed"],
  ["returned without revision request",{state:"RETURNED",grade:84},"returned_review"],
  ["Classroom done but external form unverified",{state:"TURNED_IN",externalRequired:true},"external_unverified"],
  ["external form verified server-side",{state:"TURNED_IN",externalRequired:true,externalReceipt:exactReceipt},"external_receipt_seen"],
  ["Blackboard-like matched remote receipt",{state:"TURNED_IN",receipt:exactReceipt},"receipt_verified"],
  ["receipt belongs to another assignment",{state:"NEW",receipt:{...exactReceipt,assignmentId:"other-task"}},"not_submitted_observed"],
  ["Moodle group requires all members",{state:"TURNED_IN",group:{...group,policy:"all_members",allMembersConfirmed:false},groupReceipt},"group_waiting_members"],
  ["native group all members confirmed",{state:"TURNED_IN",group:{...group,policy:"all_members",allMembersConfirmed:true},groupReceipt},"group_receipt_seen"],
  ["connector 403 despite cached receipt",{state:"TURNED_IN",receipt:exactReceipt,readbackError:"403"},"blocked_unknown"],
  ["unverified screenshot masquerades receipt",{state:"NEW",receipt:{...exactReceipt,verifiedAtSource:false}},"not_submitted_observed"],
  ["group membership unknown",{state:"TURNED_IN",group:{...group,membershipVerified:false},groupReceipt},"group_upload_unverified"],
  ["submission confirmed but summary stale",{state:"TURNED_IN",files:1,todo:"Not turned in"},"platform_turnin_seen"]
];
function naiveDone(x) {
  if (x.todo === "Not turned in") return false;
  return x.state === "TURNED_IN" || x.state === "GRADED" ||
    x.grade !== undefined || x.files > 0 || !!x.teammateSaysUploaded ||
    !!x.receipt || !!x.externalReceipt || !!x.groupReceipt;
}
function run() {
  let mismatches=0, naiveOverclaims=0, naiveMisses=0, conflicts=0;
  const sufficientlyProven=new Set(["receipt_verified","external_receipt_seen","group_receipt_seen","group_upload_and_self_ack_seen"]);
  for (const [name,fields,want] of tests) {
    const x={assignmentId:A,...fields};const got=reconcile(x);
    if(got.status!==want) throw Error(name+": expected "+want+" got "+got.status);
    if(got.flags.includes("summary_detail_conflict")) conflicts++;
    const simplistic=naiveDone(x);
    if(simplistic && !sufficientlyProven.has(want)) naiveOverclaims++;
    if(!simplistic && sufficientlyProven.has(want)) naiveMisses++;
    mismatches+=+(got.status!==want);
  }
  return {synthetic_cases:tests.length,assertions_passed:tests.length-mismatches,
    naive_done_without_strong_proof:naiveOverclaims,
    naive_not_done_despite_strong_proof:naiveMisses,
    summary_detail_conflicts_detected:conflicts,
    scope:"contract tests on authored synthetic expectations; NOT field accuracy or teacher receipt validation"};
}
if(typeof module!=="undefined" && require.main===module) console.log(JSON.stringify(run(),null,2));

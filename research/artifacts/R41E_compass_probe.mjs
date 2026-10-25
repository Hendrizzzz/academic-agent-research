// R41E: self-contained deterministic synthetic probe. Run: node research/artifacts/R41E_compass_probe.mjs
// The last case is a deliberate falsification: a silent false-clear for image-only content.
const triage = function triage(x) {
  const reasons=[];
  if(x.streamOnly) reasons.push("Action stated in Stream but absent from formal Classwork");
  if(x.pdfOnlyMilestone) reasons.push("Project milestone found only inside a document");
  if(x.formalState==="MISSING" && x.detailState==="TURNED_IN") reasons.push("To-do and submission-detail states disagree");
  if(x.groupWork && !x.individualReceipt) reasons.push("Group upload does not prove this student's acknowledgement");
  if(x.missingAgeDays>30 && !x.resolved) reasons.push("Old Missing remains unresolved");
  if(x.nextPageToken) reasons.push("Announcements have an unread result page");
  if(x.notificationOff) reasons.push("Class notifications are off; inbox cannot establish coverage");
  if(x.attachmentAccess==="blocked") reasons.push("Referenced document was not readable");
  if(x.truncated) reasons.push("Announcement summary is truncated");
  if(x.coverage==="partial") reasons.push("At least one source channel remains unchecked");
  if(x.claimedSubmitted && !x.readBack) reasons.push("No independent submission read-back");
  return {state:reasons.length?"REVIEW":x.claimedSubmitted&&x.readBack?"RECEIPT":"NO_SIGNAL",reasons};
};
const cases = [
  {
    "id": "stream",
    "course": "Course A",
    "title": "Unlisted Stream instruction",
    "source": "Announcement",
    "streamOnly": true,
    "coverage": "complete",
    "evidence": "An announcement contains an actionable deliverable; formal cards omit it.",
    "expected": "REVIEW"
  },
  {
    "id": "pdf",
    "course": "Course B",
    "title": "Long-project document milestone",
    "source": "PDF",
    "pdfOnlyMilestone": true,
    "coverage": "complete",
    "evidence": "The milestone appears in a project guide rather than on its own card.",
    "expected": "REVIEW"
  },
  {
    "id": "conflict",
    "course": "Course C",
    "title": "Submission-state discrepancy",
    "source": "To-do + detail",
    "formalState": "MISSING",
    "detailState": "TURNED_IN",
    "coverage": "complete",
    "evidence": "One view says Missing; another says Turned in.",
    "expected": "REVIEW"
  },
  {
    "id": "group",
    "course": "Course D",
    "title": "Shared file / individual status",
    "source": "Group upload",
    "groupWork": true,
    "individualReceipt": false,
    "coverage": "complete",
    "evidence": "A teammate uploaded; the student's own hand-in acknowledgement is unverified.",
    "expected": "REVIEW"
  },
  {
    "id": "old",
    "course": "Course E",
    "title": "Old unresolved work",
    "source": "Formal assignment",
    "missingAgeDays": 51,
    "resolved": false,
    "coverage": "complete",
    "evidence": "This is beyond a recent-task digest window but still unresolved.",
    "expected": "REVIEW"
  },
  {
    "id": "pages",
    "course": "Course F",
    "title": "Unfinished announcement scan",
    "source": "Stream pagination",
    "nextPageToken": "more",
    "coverage": "complete",
    "evidence": "The first API page returned a continuation token.",
    "expected": "REVIEW"
  },
  {
    "id": "mail",
    "course": "Course G",
    "title": "Muted notifications",
    "source": "Notification settings",
    "notificationOff": true,
    "coverage": "complete",
    "evidence": "No email is not proof that no work was posted.",
    "expected": "REVIEW"
  },
  {
    "id": "attachment",
    "course": "Course H",
    "title": "Document requires authorized opening",
    "source": "Drive / browser",
    "attachmentAccess": "blocked",
    "coverage": "complete",
    "evidence": "A linked file was visible in the LMS but not readable to the extractor.",
    "expected": "REVIEW"
  },
  {
    "id": "truncate",
    "course": "Course A",
    "title": "Long announcement",
    "source": "MCP summary",
    "truncated": true,
    "coverage": "complete",
    "evidence": "Only the first part of the announcement was returned.",
    "expected": "REVIEW"
  },
  {
    "id": "receipt",
    "course": "Course B",
    "title": "Read-back confirmed submission",
    "source": "Submission detail",
    "claimedSubmitted": true,
    "readBack": true,
    "coverage": "complete",
    "evidence": "Synthetic artifact is present on a read-back snapshot.",
    "expected": "RECEIPT"
  },
  {
    "id": "quiet",
    "course": "Course C",
    "title": "No actionable signal in captured records",
    "source": "Reviewed sources",
    "coverage": "complete",
    "evidence": "Only the inspected records show no outstanding event.",
    "expected": "NO_SIGNAL"
  },
  {
    "id": "blindspot",
    "course": "Course D",
    "title": "Hidden task in image-only content",
    "source": "Image/PDF",
    "coverage": "complete",
    "imageOnlyTask": true,
    "evidence": "Adversarial oracle: unparsed image contains a deadline, while extractor incorrectly reports complete.",
    "expected": "REVIEW"
  }
];
let passed=0;
for(const x of cases.filter(x=>x.id!=="blindspot")){
 const actual=triage(x).state;
 if(actual!==x.expected) throw new Error(x.id+": expected "+x.expected+", got "+actual);
 passed++;
}
const trap=cases.find(x=>x.id==="blindspot");
const actual=triage(trap).state;
if(actual!=="NO_SIGNAL") throw new Error("Expected current model's image-only blindspot");
console.log("Controls:",passed+"/11 correct classifications on designed synthetic fixtures");
console.log("RED-TEAM FAILURE: image-only obligation expected REVIEW, returned",actual);
console.log("No real Classroom/Canvas account accessed; no prevalence or recall claim.");

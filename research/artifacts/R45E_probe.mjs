// R45E: model-free synthetic evidence classification; Node.js 18+; no account data or network.
const classify = function classify(item) {
  const kinds = new Set(item.sources.map(s=>s.kind));
  const statuses = [...new Set(item.statuses || [])];
  const coverage = item.uninspected.length===0 ? "inspected-scope-only" : "partial";
  let state, reason;
  if (statuses.includes("missing") && statuses.includes("turned-in")) {
    state="CONFLICT";reason="List and detail disagree; do not infer a submission result.";
  } else if (item.receipt==="verified" && statuses.includes("turned-in")) {
    state="RECEIPT";reason="A matched receipt was observed; this does not prove other sources were checked.";
  } else if (item.receipt==="external-unconfirmed" || item.receipt==="group-unconfirmed") {
    state="VERIFY";reason="An external or group action is mentioned without matched individual verification.";
  } else if (item.intent==="optional") {
    state="OPTIONAL";reason="No binding requirement established from available evidence.";
  } else if (item.intent==="obligation" && !kinds.has("formal")) {
    state="HIDDEN-CANDIDATE";reason="Action stated outside a formal assignment; teacher authority and delivery route require checking.";
  } else if (item.intent==="obligation") {
    state="TO-DO";reason="A formal obligation is visible but proof of completion was not observed.";
  } else {
    state="UNKNOWN";reason="Insufficient evidence to determine an obligation.";
  }
  const due = item.officialDue ?? (item.announcedDue ? "Announced (not LMS field): "+item.announcedDue : "Not established");
  return {state,reason,coverage,due,plannerVisible:kinds.has("formal")};
};
const fixtures = [
  {
    "id": "A",
    "name": "Essay mentioned only in Stream",
    "intent": "obligation",
    "sources": [
      {
        "kind": "stream",
        "label": "Stream post",
        "detail": "A one-page response is requested; upload mechanism is external."
      }
    ],
    "statuses": [],
    "receipt": "none",
    "officialDue": null,
    "announcedDue": "Friday",
    "uninspected": [
      "external submission"
    ],
    "challenge": "Could this post be superseded or intended only for a subgroup?"
  },
  {
    "id": "B",
    "name": "Project milestones inside a guide",
    "intent": "obligation",
    "sources": [
      {
        "kind": "pdf",
        "label": "Course guide",
        "detail": "Proposal and draft checkpoints appear in a project timeline."
      }
    ],
    "statuses": [],
    "receipt": "none",
    "officialDue": null,
    "announcedDue": "Multiple checkpoint dates",
    "uninspected": [
      "later teacher edits",
      "formal cards"
    ],
    "challenge": "Did an updated rubric change milestone dates?"
  },
  {
    "id": "C",
    "name": "To-do and detail disagree",
    "intent": "obligation",
    "sources": [
      {
        "kind": "formal",
        "label": "To-do",
        "detail": "Missing"
      },
      {
        "kind": "detail",
        "label": "Task detail",
        "detail": "Turned in"
      }
    ],
    "statuses": [
      "missing",
      "turned-in"
    ],
    "receipt": "none",
    "officialDue": "Tuesday",
    "announcedDue": null,
    "uninspected": [
      "receipt"
    ],
    "challenge": "Which status is authoritative after a sync delay?"
  },
  {
    "id": "D",
    "name": "Group upload by teammate",
    "intent": "obligation",
    "sources": [
      {
        "kind": "formal",
        "label": "Classwork",
        "detail": "Team presentation task"
      },
      {
        "kind": "comment",
        "label": "Private comment",
        "detail": "Another member says they uploaded the common deliverable."
      }
    ],
    "statuses": [
      "turned-in"
    ],
    "receipt": "group-unconfirmed",
    "officialDue": null,
    "announcedDue": null,
    "uninspected": [
      "shared attachment"
    ],
    "challenge": "Does the teacher accept one upload for the whole group?"
  },
  {
    "id": "E",
    "name": "Submission receipt matched",
    "intent": "obligation",
    "sources": [
      {
        "kind": "formal",
        "label": "Classwork",
        "detail": "Individual upload requested"
      },
      {
        "kind": "receipt",
        "label": "Submission detail",
        "detail": "Receipt linked to the same assignment."
      }
    ],
    "statuses": [
      "turned-in"
    ],
    "receipt": "verified",
    "officialDue": "Wednesday",
    "announcedDue": null,
    "uninspected": [
      "later teacher changes"
    ],
    "challenge": "Was there a resubmission request after the receipt?"
  },
  {
    "id": "F",
    "name": "Optional resource",
    "intent": "optional",
    "sources": [
      {
        "kind": "stream",
        "label": "Stream post",
        "detail": "Optional reading, no required response."
      }
    ],
    "statuses": [],
    "receipt": "none",
    "officialDue": null,
    "announcedDue": null,
    "uninspected": [],
    "challenge": "Does a later teacher announcement make it required?"
  },
  {
    "id": "G",
    "name": "External form without proof",
    "intent": "obligation",
    "sources": [
      {
        "kind": "formal",
        "label": "Classwork",
        "detail": "Respond via linked form."
      }
    ],
    "statuses": [],
    "receipt": "external-unconfirmed",
    "officialDue": null,
    "announcedDue": null,
    "uninspected": [
      "external form"
    ],
    "challenge": "Is form completion acknowledged outside the LMS?"
  },
  {
    "id": "H",
    "name": "Unclear information post",
    "intent": "unknown",
    "sources": [
      {
        "kind": "stream",
        "label": "Announcement",
        "detail": "A topic is mentioned without a deliverable."
      }
    ],
    "statuses": [],
    "receipt": "none",
    "officialDue": null,
    "announcedDue": null,
    "uninspected": [
      "teacher comments"
    ],
    "challenge": "Is this merely a reminder or a task?"
  }
];
const expected = ["HIDDEN-CANDIDATE","HIDDEN-CANDIDATE","CONFLICT","VERIFY","RECEIPT","OPTIONAL","VERIFY","UNKNOWN"];
let count=0;
for(const [i,f] of fixtures.entries()) {const v=classify(f);if(v.state!==expected[i]) throw Error(f.id+' category');if(v.coverage!==(f.uninspected.length?'partial':'inspected-scope-only'))throw Error(f.id+' coverage');count+=2;}
if(classify(fixtures[6]).due!=='Not established')throw Error('invented due');count++;
if(classify({...fixtures[4],receipt:'none'}).state==='RECEIPT')throw Error('fabricated receipt');count++;
if(classify({...fixtures[5],intent:'obligation'}).state!=='HIDDEN-CANDIDATE')throw Error('adversarial mislabel experiment changed');count++;
console.log('PASS '+count+' deterministic assertions; KNOWN FAILURE: upstream wrong intent label makes optional content look actionable. These are synthetic unit tests, not usability or LMS results.');

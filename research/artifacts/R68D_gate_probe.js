// R68D synthetic OAuth/coverage decision test; NO live school credentials or network.
// Reproduce: node research/artifacts/R68D_gate_probe.js
const cases = [
  {
    "id": "G01_allow_read",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "verified_sources",
      "evidenceCount": 3,
      "noTasksClaim": false
    }
  },
  {
    "id": "G02_admin_blocked_app",
    "input": {
      "accountMatch": true,
      "oauth": "admin_policy_enforced",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {},
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "api_blocked",
      "evidenceCount": 0,
      "noTasksClaim": false
    }
  },
  {
    "id": "G03_classroom_api_disabled",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": false,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "api_blocked",
      "evidenceCount": 0,
      "noTasksClaim": false
    }
  },
  {
    "id": "G04_missing_announcements_scope",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": false,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "denied",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "partial",
      "evidenceCount": 2,
      "noTasksClaim": false
    }
  },
  {
    "id": "G05_drive_attachment_404",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "not_found",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "partial",
      "evidenceCount": 3,
      "noTasksClaim": false
    }
  },
  {
    "id": "G06_private_comment_unread",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "not_scanned"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "partial",
      "evidenceCount": 3,
      "noTasksClaim": false
    }
  },
  {
    "id": "G07_token_revoked",
    "input": {
      "accountMatch": true,
      "oauth": "revoked",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {},
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "api_blocked",
      "evidenceCount": 0,
      "noTasksClaim": false
    }
  },
  {
    "id": "G08_wrong_google_profile",
    "input": {
      "accountMatch": false,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "wrong_account",
      "evidenceCount": 0,
      "noTasksClaim": false
    }
  },
  {
    "id": "G09_bona_fide_zero_work",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "empty",
        "announcements": "empty",
        "attachments": "empty",
        "submissions": "empty",
        "comments": "empty"
      },
      "courseworkTasks": 0,
      "streamTasks": 0,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "verified_sources",
      "evidenceCount": 0,
      "noTasksClaim": true
    }
  },
  {
    "id": "G10_transient_503",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "error_503",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "partial",
      "evidenceCount": 2,
      "noTasksClaim": false
    }
  },
  {
    "id": "G11_coursework_readable_but_400_comments",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "error_400"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "partial",
      "evidenceCount": 3,
      "noTasksClaim": false
    }
  },
  {
    "id": "G12_api_turnin_project_mismatch",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": true
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": true
    },
    "expected": {
      "state": "verified_sources",
      "evidenceCount": 3,
      "noTasksClaim": false
    }
  },
  {
    "id": "G13_api_turnin_candidate_not_receipt",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": true
      },
      "sources": {
        "coursework": "ok",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": true,
      "studentCanModify": true
    },
    "expected": {
      "state": "verified_sources",
      "evidenceCount": 3,
      "noTasksClaim": false
    }
  },
  {
    "id": "G14_stale_snapshot",
    "input": {
      "accountMatch": true,
      "oauth": "granted",
      "classroomApiEnabled": true,
      "scopes": {
        "courses": true,
        "coursework": true,
        "announcements": true,
        "write": false
      },
      "sources": {
        "coursework": "stale",
        "announcements": "ok",
        "attachments": "ok",
        "submissions": "ok",
        "comments": "ok"
      },
      "courseworkTasks": 2,
      "streamTasks": 1,
      "associatedWithDeveloper": false,
      "studentCanModify": false
    },
    "expected": {
      "state": "partial",
      "evidenceCount": 1,
      "noTasksClaim": false
    }
  }
];
function assess(c) {
  const keys=["coursework","announcements","attachments","submissions","comments"];
  const cov={};
  for (const k of keys) cov[k]=c.sources[k]??"not_scanned";
  const snapshotCount=(cov.coursework==="ok"?c.courseworkTasks||0:0)+(cov.announcements==="ok"?c.streamTasks||0:0);
  let state="partial";
  if (!c.accountMatch) state="wrong_account";
  else if (c.oauth!=="granted" || !c.classroomApiEnabled) state="api_blocked";
  else if (keys.every(k=>cov[k]==="ok"||cov[k]==="empty")&&c.scopes.courses&&c.scopes.coursework&&c.scopes.announcements) state="verified_sources";
  const evidenceCount=(state==="wrong_account"||state==="api_blocked")?0:snapshotCount;
  const noTasksClaim = state==="verified_sources"&&evidenceCount===0;
  const apiTurnInCandidate=state!=="api_blocked"&&state!=="wrong_account"&&c.scopes.write===true&&c.associatedWithDeveloper===true&&c.studentCanModify===true;
  const flags=[];
  if(!c.accountMatch) flags.push("identity mismatch");
  if(c.oauth!=="granted") flags.push("OAuth "+c.oauth);
  if(!c.classroomApiEnabled) flags.push("Classroom API admin setting off");
  if(!c.scopes.courses||!c.scopes.coursework||!c.scopes.announcements) flags.push("missing read scopes");
  for(const k of keys) if(cov[k]!=="ok"&&cov[k]!=="empty") flags.push(k+":"+cov[k]);
  return {state,evidenceCount,noTasksClaim,apiTurnInCandidate,flags};
}
let passed=0;
for (const t of cases) {
 const got=assess(t.input);
 for(const [key,value] of Object.entries(t.expected)) if (got[key]!==value) throw Error(t.id+" "+key+" expected "+value+" got "+got[key]);
 if(t.id==="G12_api_turnin_project_mismatch"&&got.apiTurnInCandidate) throw Error("False turn-in");
 if(t.id==="G13_api_turnin_candidate_not_receipt"&&!got.apiTurnInCandidate) throw Error("Missing candidate");
 if(got.noTasksClaim && got.state!=="verified_sources")throw Error("False all-clear");
 console.log(t.id+": PASS "+got.state+" visibleTasks="+got.evidenceCount+" noTasksClaim="+got.noTasksClaim+" apiTurnInCandidate="+got.apiTurnInCandidate);
 passed++;
}
console.log("PASS "+passed+"/"+cases.length+" synthetic assertions; not a Google authorization experiment.");

// R27A offline deterministic fixture probe; synthetic conditions only; no network or school access.
// Run: node research/artifacts/R27A_coverage_probe.mjs
function evaluate(s) {
  const required = s.required || [];
  const channelById = new Map((s.channels || []).map(c => [c.id, c]));
  const gaps = [];
  for (const id of required) {
    const c = channelById.get(id);
    if (!c) { gaps.push(`${id}:not_instrumented`); continue; }
    if (c.state !== "ok") { gaps.push(`${id}:${c.state}`); continue; }
    if (c.seen !== c.total) gaps.push(`${id}:pagination_incomplete`);
    if (c.ageHours > 24) gaps.push(`${id}:stale`);
  }
  const uniqueChanges = new Set((s.events || []).filter(e => e.kind === "requirement" || e.kind === "revision").map(e => `${e.source}:${e.id}:${e.version}`));
  const claimsByTask = new Map();
  for (const c of s.claims || []) {
    if (!claimsByTask.has(c.task)) claimsByTask.set(c.task, new Set());
    claimsByTask.get(c.task).add(c.status);
  }
  const disagreements = [...claimsByTask].filter(([, states]) => states.size > 1).map(([task]) => task);
  const actionsAtRisk = (s.actions || []).filter(a => a.mutating && a.outcome !== "receipt_verified").map(a => a.id);
  const verdict = gaps.length ? "unverified" : uniqueChanges.size || disagreements.length || actionsAtRisk.length ? "attention" : "limited_clean";
  return {verdict, gaps, changes:uniqueChanges.size, disagreements, actionsAtRisk,
    scope: required.length ? required.join(",") : "none",
    claim: verdict === "limited_clean" ? "No detected changes within verified scope, not proof of no work" :
      verdict === "unverified" ? "Cannot establish source coverage" : "Attention needed; no global completion claim",
    safeToRetryMutation: false};
}
const fixture = [
  {
    "name": "quiet scoped scan",
    "required": [
      "coursework",
      "announcements"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      },
      {
        "id": "announcements",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "expected": "limited_clean"
  },
  {
    "name": "stream-only assignment",
    "required": [
      "coursework",
      "announcements"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      },
      {
        "id": "announcements",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "events": [
      {
        "kind": "requirement",
        "source": "announcements",
        "id": "a",
        "version": 1
      }
    ],
    "expected": "attention"
  },
  {
    "name": "blocked PDF",
    "required": [
      "coursework",
      "attachments"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      },
      {
        "id": "attachments",
        "state": "forbidden"
      }
    ],
    "expected": "unverified"
  },
  {
    "name": "lazy rendered page",
    "required": [
      "announcements"
    ],
    "channels": [
      {
        "id": "announcements",
        "state": "ok",
        "total": 2,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "expected": "unverified"
  },
  {
    "name": "stale quiet source",
    "required": [
      "announcements"
    ],
    "channels": [
      {
        "id": "announcements",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 49
      }
    ],
    "expected": "unverified"
  },
  {
    "name": "edited old announcement",
    "required": [
      "announcements"
    ],
    "channels": [
      {
        "id": "announcements",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "events": [
      {
        "kind": "revision",
        "source": "announcements",
        "id": "old",
        "version": 2
      }
    ],
    "expected": "attention"
  },
  {
    "name": "contradictory submission views",
    "required": [
      "coursework"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "claims": [
      {
        "task": "essay",
        "status": "missing"
      },
      {
        "task": "essay",
        "status": "submitted"
      }
    ],
    "expected": "attention"
  },
  {
    "name": "group uploader unknown",
    "required": [
      "coursework"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "actions": [
      {
        "id": "group_upload",
        "mutating": true,
        "outcome": "claimed"
      }
    ],
    "expected": "attention"
  },
  {
    "name": "duplicated stream event",
    "required": [
      "announcements"
    ],
    "channels": [
      {
        "id": "announcements",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "events": [
      {
        "kind": "requirement",
        "source": "announcements",
        "id": "b",
        "version": 1
      },
      {
        "kind": "requirement",
        "source": "announcements",
        "id": "b",
        "version": 1
      }
    ],
    "expected": "attention",
    "expectedChanges": 1
  },
  {
    "name": "unknown outcome following submission timeout",
    "required": [
      "coursework"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "actions": [
      {
        "id": "turn_in",
        "mutating": true,
        "outcome": "unknown"
      }
    ],
    "expected": "attention"
  },
  {
    "name": "OAuth expired",
    "required": [
      "coursework"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "reauth_required"
      }
    ],
    "expected": "unverified"
  },
  {
    "name": "unconfigured connector",
    "required": [
      "coursework"
    ],
    "channels": [],
    "expected": "unverified"
  },
  {
    "name": "verified receipt and no new changes",
    "required": [
      "coursework"
    ],
    "channels": [
      {
        "id": "coursework",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "actions": [
      {
        "id": "submit",
        "mutating": true,
        "outcome": "receipt_verified"
      }
    ],
    "expected": "limited_clean"
  },
  {
    "name": "throttled endpoint",
    "required": [
      "announcements"
    ],
    "channels": [
      {
        "id": "announcements",
        "state": "429"
      }
    ],
    "expected": "unverified"
  },
  {
    "name": "changed PDF milestone",
    "required": [
      "attachments"
    ],
    "channels": [
      {
        "id": "attachments",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "events": [
      {
        "kind": "requirement",
        "source": "attachments",
        "id": "milestone",
        "version": 1
      }
    ],
    "expected": "attention"
  },
  {
    "name": "push missed announcement but periodic listing found it",
    "required": [
      "announcements"
    ],
    "channels": [
      {
        "id": "announcements",
        "state": "ok",
        "total": 1,
        "seen": 1,
        "ageHours": 1
      }
    ],
    "events": [
      {
        "kind": "revision",
        "source": "announcements",
        "id": "quiet",
        "version": 3
      }
    ],
    "expected": "attention"
  }
];
const rows=fixture.map(c=>{const result=evaluate(c);return {name:c.name,expected:c.expected,actual:result.verdict,pass:result.verdict===c.expected&&(c.expectedChanges===undefined||c.expectedChanges===result.changes)&&!result.safeToRetryMutation,naiveFalseGreen:(c.events||[]).length===0&&c.expected!=="limited_clean",...result};});
const result={as_of:"2026-10-25",type:"offline synthetic deterministic test",scenarioCount:rows.length,passed:rows.filter(x=>x.pass).length,naiveFalseGreen:rows.filter(x=>x.naiveFalseGreen).length,guardFalseGreen:rows.filter(x=>x.actual==="limited_clean"&&x.expected!=="limited_clean").length,rows};
console.log(JSON.stringify(result,null,2));
if(result.passed!==rows.length) process.exitCode=1;

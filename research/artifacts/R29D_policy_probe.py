#!/usr/bin/env python3
"""R29D synthetic permission-gate fixture. No network, LMS, browser, or account access."""

ALLOW, HOLD, BLOCK = "ALLOW", "HOLD", "BLOCK"

def decide(c):
    if c["route"] == "consumer_ui" and c["background"]:
        return BLOCK
    if c["route"] == "supported_plan_auth" and c["background"] and not c["bg_consent"]:
        return HOLD
    if c["route"] == "unpaid_external_api":
        if c["private_data"]:
            return BLOCK
        if c["personal_use"]:
            return HOLD

    if c["action"] in {"ideate", "summarize", "draft", "rewrite"}:
        if c["policy"] == "deny":
            return BLOCK
        if c["policy"] == "unknown":
            return HOLD
        if c["policy"] == "limited" and c["action"] not in c["allowed_actions"]:
            return BLOCK

    if c["action"] in {"upload", "submit"}:
        if c["lms"] == "classroom" and not c["write_authority"]:
            return BLOCK
        if not c["write_authority"] or c["group_owned"] or not c["approval"]:
            return HOLD

    if c["action"] == "browser_submit":
        return HOLD if c["policy"] != "deny" else BLOCK
    return ALLOW

DEFAULT = dict(
    action="read", lms="none", write_authority=False, policy="allow",
    allowed_actions=(), approval=False, route="local", background=False,
    bg_consent=False, private_data=False, personal_use=False,
    group_owned=False,
)

def case(cid, expected, **overrides):
    item = DEFAULT | overrides
    item["id"], item["expected"] = cid, expected
    return item

CASES = [
    case("C01", ALLOW, action="read", lms="classroom"),
    case("C02", BLOCK, action="submit", lms="classroom", approval=True),
    case("C03", BLOCK, action="upload", lms="classroom", approval=True),
    case("C04", HOLD, action="submit", lms="canvas", write_authority=True),
    case("C05", ALLOW, action="submit", lms="canvas", write_authority=True, approval=True),
    case("C06", BLOCK, action="draft", policy="deny"),
    case("C07", ALLOW, action="ideate", policy="limited", allowed_actions=("ideate",)),
    case("C08", BLOCK, action="draft", policy="limited", allowed_actions=("ideate",)),
    case("C09", HOLD, action="draft", policy="unknown"),
    case("C10", BLOCK, action="draft", route="consumer_ui", background=True),
    case("C11", HOLD, action="draft", route="supported_plan_auth", background=True),
    case("C12", ALLOW, action="draft", route="supported_plan_auth", background=True, bg_consent=True),
    case("C13", BLOCK, action="summarize", route="unpaid_external_api", private_data=True),
    case("C14", HOLD, action="summarize", route="unpaid_external_api", personal_use=True),
    case("C15", HOLD, action="browser_submit", lms="classroom", policy="allow", approval=True),
    case("C16", HOLD, action="submit", lms="canvas", write_authority=True, approval=True, group_owned=True),
]

def main():
    bad = []
    for c in CASES:
        got = decide(c)
        ok = got == c["expected"]
        print(f'{"PASS" if ok else "FAIL"} {c["id"]}: expected={c["expected"]} got={got}')
        if not ok:
            bad.append(c["id"])
    print(f"R29D policy probe: {len(CASES)-len(bad)}/{len(CASES)} cases matched expected decisions")
    return 1 if bad else 0

if __name__ == "__main__":
    raise SystemExit(main())

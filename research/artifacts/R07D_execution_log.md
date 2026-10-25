# R07D execution log — 2026-10-25 (Asia/Manila)

**Machine:** Linux 6.18.55 x86_64; Chromium 144.0.7559.96 (Debian). Playwright Python, BeautifulSoup4, localhost Python HTTP server. **Zero live school account access.** Test program: standalone `R07D_browser_probe.py` supplied as a downloadable script with the research response; the fixture in this repository preserves its core DOM case.

## Executed

| # | Probe | Actual observation | Outcome / evidence class |
|---|---|---|---|
| 1 | Parse initial synthetic DOM, before lazy Stream expansion | F1,F2,F3 visible; S1 absent | PASS — deterministic synthetic |
| 2 | Add older Stream post (simulated lazy load) | F1,F2,F3,S1 visible; S1 recovered | PASS — deterministic synthetic, **not an observed browser click** |
| 3 | Preserve conflicting task state | detail=ASSIGNED, todo=MISSING | PASS — deterministic synthetic |
| 4 | Inject account drift + inaccessible rubric | UI A/server B; HTTP 403 fixture condition; `all_clear=false` | PASS — synthetic logic, **HTTP 403 state injected** |
| 5 | Complete synthetic Stream but leave PDF inaccessible | Stream complete-in-fixture; PDF unreadable; `all_clear=false` | PASS — synthetic logic |
| 6 | Request locally hosted fixture with Python HTTP client | HTTP 200, 709 bytes | PASS — real local HTTP request |
| 7 | Playwright persistent Chromium with MV3 content script, navigate to localhost | `Page.goto: net::ERR_BLOCKED_BY_ADMINISTRATOR` at loopback URL | **BLOCKED**, no DOM/extension pass claim |
| 8 | Launch separate isolated Chromium with non-default profile, attach via Playwright CDP | Browser endpoint connected, one context | **PASS — real protocol handshake**, not a signed-in-page test |

Unit-test count: **6/6 passed**. Browser-page automation: **0 confirmed navigations**. External CDP connection: **1 confirmed handshake**. No focus, school auth or submission observations.

## Not run

Chrome >=144 consented `--autoConnect` to a real Chrome login; Brave binary/extensions; Chrome default-profile debugging denial; Windows/macOS OS-focus test; minimized/occluded trusted inputs; institution-managed policy/MFA; Classroom API vs browser parity; school submissions. These require separate authorized fixtures/devices.

## Replication instruction

Serve `R07D_synthetic_fixture.html` on localhost from a test origin, inspect initial `[data-task-id]` count (3), click **Load older posts** (count 4), then simulate a 403 for `/rubric.pdf`. Treat missing DOM, forbidden attachments and profile identity mismatches as **unknown coverage**, never proof of no assignments. Run repeat tests on an unmanaged machine because this runtime's browser navigation is policy-blocked; do not bypass an institution's device restrictions. For full Python probe including separate CDP handshake and machine-readable JSON, use the supplied companion script and log.

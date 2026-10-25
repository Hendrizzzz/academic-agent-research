# R07B browser smoke execution — 2026-10-25 (Asia/Manila)
Environment: Debian Linux, Chromium 144.0.7559.96, Python Playwright 1.57.0.
Command: python R07B_browser_smoke.py
Read-only, synthetic HTML via page.set_content; no school session accessed.
Result: PASS (assertions completed, exit 0).

```json
{
  "conflicting_states_retained": true,
  "cookie_added": true,
  "formal_cards": 2,
  "inaccessible_attachment_flagged": true,
  "profile_persistence_after_restart": true,
  "scope": "synthetic local HTML only; no network/site auth/focus measured",
  "separate_profile_no_leakage": true,
  "stream_tasks": 1
}
```

First attempt to navigate a local HTTP fixture (127.0.0.1) returned net::ERR_BLOCKED_BY_ADMINISTRATOR; a Playwright-intercepted fictional HTTPS origin also returned that error. These attempts did not establish a real-site login or CDP failure. The subsequent smoke test uses in-memory HTML and Chromium cookie storage to avoid the environment's network restriction. The fixture has two formal cards and one Stream-only item; its conflict and inaccessible-attachment markers are deliberately synthetic. This test does NOT establish Brave compatibility, focus isolation, screenshot input trust, school policy, SSO robustness, or actual user-task coverage. Do not use synthetic credentials as production storage guidance.

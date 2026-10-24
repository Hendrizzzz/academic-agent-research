#!/usr/bin/env bash
# NPR01 reproducible PUBLIC-REPO, NO-CREDENTIALS smoke run-off.
# Prerequisites: git, Python 3.11+, Node 20+, npm, network for checkout/dependencies.
# NEVER supply school tokens, invoke LMS writes, or use production school accounts.
set -euo pipefail
root="${1:-$(mktemp -d)}"
mkdir -p "$root"
root="$(cd "$root" && pwd)"
printf 'NPR01 workdir: %s\n' "$root"
for tool in git python3 node npm; do command -v "$tool" >/dev/null || { echo "Missing: $tool" >&2; exit 2; }; done
python3 -c 'import sys; assert sys.version_info >= (3, 11), "Python >=3.11 required"'
node -e 'if (Number(process.versions.node.split(".")[0]) < 20) process.exit(2)'
git clone --depth 1 https://github.com/Mattlo0546/classroom-mcp.git "$root/classroom-mcp"
git clone --depth 1 https://github.com/Shoberman2/schoolbridge.git "$root/schoolbridge"
git clone --depth 1 https://github.com/vishalsachdev/canvas-mcp.git "$root/canvas-mcp"
printf '\nPUBLIC checkout hashes (pin for comparison):\n'
for name in classroom-mcp schoolbridge canvas-mcp; do printf '%s ' "$name"; git -C "$root/$name" rev-parse HEAD; done
printf '\n[1] Classroom MCP published offline fake-Google tests\n'
(cd "$root/classroom-mcp" && env -u GOOGLE_CLIENT_SECRETS -u CLASSROOM_MCP_HOME python3 tests/test_classroom.py)
printf '\n[2] schoolbridge published mock/events/ICS tests\n'
(cd "$root/schoolbridge" && npm ci --ignore-scripts && env -u CANVAS_ACCESS_TOKEN -u CANVAS_TOKEN -u CANVAS_BASE_URL npm test)
printf '\n[3] Canvas MCP core/security tests (no Canvas credentials)\n'
(
  cd "$root/canvas-mcp"
  python3 -m venv .venv
  .venv/bin/python -m pip install -e . pytest pytest-asyncio pyyaml
  env -u CANVAS_API_TOKEN -u CANVAS_API_URL -u CANVAS_ACCESS_TOKEN .venv/bin/python -m pytest -q tests/core tests/security
)
printf '\nDone: mock/unit-test results only. No live LMS, install reliability, or production correctness established.\n'

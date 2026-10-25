#!/usr/bin/env python3
"""R66C provider worker preflight.

Purpose: prove a *worker* is callable before an unattended academic job is dequeued.
This does not inspect LMS data and does not claim source coverage.

Examples:
  python R66C_worker_preflight.py codex
  python R66C_worker_preflight.py antigravity
  python R66C_worker_preflight.py --self-test

The probe prompt is intentionally content-free. It should not contain student data.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from typing import Sequence

PROBE = "Reply with exactly READY. Do not use tools or access files."

@dataclass
class ProbeResult:
    provider: str
    ready: bool
    classification: str
    exit_code: int | None
    elapsed_ms: int
    detail: str


def classify(text: str, returncode: int | None, timed_out: bool = False) -> str:
    s = text.lower()
    if timed_out:
        return "timeout"
    rules = [
        ("missing_auth", r"authentication required|not signed in|not logged in|login required|invalid_grant|refresh[_ -]?token.*invalid|token_exchange_failed|401\\b"),
        ("quota_exhausted", r"usage limit|subscription[_ -]?sharing[_ -]?usage[_ -]?limit|rate limit|quota|429\\b"),
        ("not_entitled", r"not eligible|not entitled|permission denied|forbidden|403\\b"),
        ("service_unavailable", r"temporarily unavailable|service unavailable|workspace routing|503\\b"),
    ]
    for label, pattern in rules:
        if re.search(pattern, s):
            return label
    if returncode == 0:
        return "ready"
    return "unknown_failure"


def command_for(provider: str) -> list[str]:
    if provider == "codex":
        # `exec` is OpenAI's documented non-interactive/CI surface.
        return ["codex", "exec", "--skip-git-repo-check", PROBE]
    if provider == "antigravity":
        # `-p` is Google's documented autonomous non-interactive surface.
        return ["agy", "-p", PROBE]
    raise ValueError(provider)


def probe(provider: str, timeout: int = 90) -> ProbeResult:
    cmd = command_for(provider)
    binary = cmd[0]
    if shutil.which(binary) is None:
        return ProbeResult(provider, False, "binary_missing", None, 0, f"{binary} not found on PATH")
    start = time.monotonic()
    try:
        # DEVNULL is deliberate: recent Codex automation reports show a non-TTY
        # invocation can otherwise wait for stdin after producing output.
        cp = subprocess.run(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            check=False,
        )
        elapsed = int((time.monotonic() - start) * 1000)
        merged = (cp.stdout or "") + "\n" + (cp.stderr or "")
        c = classify(merged, cp.returncode)
        detail = merged.strip()[-1000:] or f"exit={cp.returncode}"
        return ProbeResult(provider, c == "ready", c, cp.returncode, elapsed, detail)
    except subprocess.TimeoutExpired as e:
        elapsed = int((time.monotonic() - start) * 1000)
        merged = ((e.stdout or "") if isinstance(e.stdout, str) else "") + "\n" + ((e.stderr or "") if isinstance(e.stderr, str) else "")
        return ProbeResult(provider, False, classify(merged, None, timed_out=True), None, elapsed, merged.strip()[-1000:] or "probe timed out")


def self_test() -> None:
    cases: Sequence[tuple[str, int | None, bool, str]] = [
        ("ok READY", 0, False, "ready"),
        ("HTTP 429 subscription_sharing_usage_limit_exceeded", 1, False, "quota_exhausted"),
        ("403 not eligible for plan sharing", 1, False, "not_entitled"),
        ("authentication required", 1, False, "missing_auth"),
        ("token_exchange_failed", 1, False, "missing_auth"),
        ("503 workspace routing failed", 1, False, "service_unavailable"),
        ("mystery crash", 2, False, "unknown_failure"),
        ("", None, True, "timeout"),
    ]
    failures = []
    for text, rc, timed_out, expected in cases:
        got = classify(text, rc, timed_out)
        if got != expected:
            failures.append({"input": text, "expected": expected, "got": got})
    payload = {"cases": len(cases), "passed": len(cases) - len(failures), "failures": failures}
    print(json.dumps(payload, indent=2))
    if failures:
        raise SystemExit(1)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("provider", nargs="?", choices=["codex", "antigravity"])
    p.add_argument("--timeout", type=int, default=90)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.provider:
        p.error("provider is required unless --self-test is used")
    print(json.dumps(asdict(probe(args.provider, args.timeout)), indent=2))


if __name__ == "__main__":
    main()

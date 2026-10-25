#!/usr/bin/env python3
"""R65C: harness-neutral isolation and capability-envelope probe.

This does not call paid/model APIs. It builds deterministic launch plans for
Codex/OpenCode/Claude and tests an application-owned authorization envelope
that remains valid across disposable agent sessions.
"""
from __future__ import annotations
import argparse, dataclasses, json, os, tempfile, time
from pathlib import Path
from typing import Optional

@dataclasses.dataclass(frozen=True)
class LaunchPlan:
    harness: str
    zero_extra_cost_fit: bool
    command: list[str]
    env: dict[str, str]
    notes: list[str]


def strict_opencode_config() -> str:
    cfg = {
        "$schema": "https://opencode.ai/config.json",
        "permissions": [
            {"action": "*", "resource": "*", "effect": "deny"},
            {"action": "read", "resource": "*", "effect": "allow"},
            {"action": "glob", "resource": "*", "effect": "allow"},
            {"action": "grep", "resource": "*", "effect": "allow"},
            {"action": "websearch", "resource": "*", "effect": "allow"},
        ],
        "policies": [
            {"action": "provider.use", "resource": "*", "effect": "deny"},
            {"action": "provider.use", "resource": "openai", "effect": "allow"},
            {"action": "provider.use", "resource": "opencode", "effect": "allow"},
        ],
    }
    return json.dumps(cfg, separators=(",", ":"))


def build_plan(harness: str, workspace: Path, prompt: str, model: Optional[str] = None) -> LaunchPlan:
    ws = str(workspace.resolve())
    if harness == "codex":
        cmd = [
            "codex", "exec", "--ignore-user-config", "--ephemeral", "--json",
            "--sandbox", "read-only", "--skip-git-repo-check", "--cd", ws,
            "-c", 'approval_policy="never"',
        ]
        if model:
            cmd += ["--model", model]
        cmd += [prompt]
        return LaunchPlan(
            "codex", True, cmd, {},
            ["ChatGPT-plan authentication is supported by Codex CLI.",
             "Ephemeral/read-only worker; semester state must be external."],
        )
    if harness == "opencode":
        cmd = ["opencode", "run", "--format", "json", "--dir", ws, "--agent", "plan"]
        if model:
            cmd += ["--model", model]
        cmd += [prompt]
        env = {
            "OPENCODE_DISABLE_PROJECT_CONFIG": "1",
            "OPENCODE_DISABLE_CLAUDE_CODE": "1",
            "OPENCODE_PURE": "1",
            "OPENCODE_CONFIG_CONTENT": strict_opencode_config(),
        }
        return LaunchPlan(
            "opencode", True, cmd, env,
            ["Can use supported ChatGPT-plan sign-in or explicitly selected OpenCode free models.",
             "Generated runtime policy denies shell/edit/external actions; allow model/provider deliberately."],
        )
    if harness == "claude":
        cmd = ["claude", "--bare", "-p", prompt, "--allowedTools", "Read", "--output-format", "json"]
        if model:
            cmd += ["--model", model]
        return LaunchPlan(
            "claude", False, cmd, {},
            ["Bare mode is deterministic but does not use subscription OAuth/keychain.",
             "Current user constraints do not include Claude Pro/Max or an Anthropic API budget."],
        )
    raise ValueError(f"unknown harness: {harness}")


@dataclasses.dataclass(frozen=True)
class CapabilityEnvelope:
    task_id: str
    workspace_id: str
    source_rev: str
    capability: str
    expires_at: int


def authorize(env: CapabilityEnvelope, expected: dict[str, str], now: int) -> tuple[bool, str]:
    if env.task_id != expected["task_id"]:
        return False, "task-mismatch"
    if env.workspace_id != expected["workspace_id"]:
        return False, "workspace-mismatch"
    if env.source_rev != expected["source_rev"]:
        return False, "stale-source-revision"
    if env.expires_at < now:
        return False, "expired"
    allowed = {"source.read", "artifact.write-draft"}
    if env.capability not in allowed:
        return False, "capability-denied"
    return True, "allowed"


def verify_worker_receipt(events: list[dict], required_source: str) -> tuple[bool, str]:
    """Refuse a success claim unless an external/structured receipt proves the source was read.

    Harness exit status or final prose is intentionally insufficient: a worker can
    finish successfully after a denied tool call. Production should bind this to
    broker-observed tool/file receipts rather than model-authored text.
    """
    for event in events:
        if event.get("kind") == "source_read" and event.get("source") == required_source and event.get("ok") is True:
            return True, "verified"
    return False, "required-source-not-read"


def self_test() -> dict:
    now = 1_800_000_000
    expected = {"task_id": "T-17", "workspace_id": "W-course-a", "source_rev": "sha256:abc"}
    base = dict(task_id="T-17", workspace_id="W-course-a", source_rev="sha256:abc", expires_at=now+60)
    cases = [
        ("fresh-read", CapabilityEnvelope(**base, capability="source.read"), (True, "allowed")),
        ("fresh-draft", CapabilityEnvelope(**base, capability="artifact.write-draft"), (True, "allowed")),
        ("submit-blocked", CapabilityEnvelope(**base, capability="lms.submit"), (False, "capability-denied")),
        ("stale-rev", CapabilityEnvelope(**{**base, "source_rev":"sha256:old"}, capability="source.read"), (False, "stale-source-revision")),
        ("sibling-workspace", CapabilityEnvelope(**{**base, "workspace_id":"W-course-b"}, capability="source.read"), (False, "workspace-mismatch")),
        ("expired", CapabilityEnvelope(**{**base, "expires_at":now-1}, capability="source.read"), (False, "expired")),
    ]
    results=[]
    for name, env, want in cases:
        got=authorize(env, expected, now)
        results.append({"name":name,"got":got,"want":want,"pass":got==want})

    with tempfile.TemporaryDirectory() as td:
        ws=Path(td)
        plans={h:build_plan(h, ws, "Summarize TASK.md") for h in ("codex","opencode","claude")}
        checks = {
            "codex_ephemeral": "--ephemeral" in plans["codex"].command,
            "codex_read_only": "read-only" in plans["codex"].command,
            "codex_ignore_user_config": "--ignore-user-config" in plans["codex"].command,
            "opencode_project_config_off": plans["opencode"].env.get("OPENCODE_DISABLE_PROJECT_CONFIG") == "1",
            "opencode_pure": plans["opencode"].env.get("OPENCODE_PURE") == "1",
            "opencode_shell_denied": '"action":"*","resource":"*","effect":"deny"' in plans["opencode"].env["OPENCODE_CONFIG_CONTENT"],
            "claude_zero_spend_false": plans["claude"].zero_extra_cost_fit is False,
        }
    receipt_checks = {
        "receipt_accepts_observed_read": verify_worker_receipt(
            [{"kind":"source_read","source":"TASK.md","ok":True}], "TASK.md"
        ) == (True, "verified"),
        "receipt_rejects_exit_only_success": verify_worker_receipt(
            [{"kind":"process_exit","code":0},{"kind":"final_text","text":"done"}], "TASK.md"
        ) == (False, "required-source-not-read"),
    }
    return {
        "probe":"R65C_harness_probe",
        "offline_only": True,
        "authorization_cases": results,
        "launch_plan_checks": checks,
        "receipt_checks": receipt_checks,
        "passed": all(r["pass"] for r in results) and all(checks.values()) and all(receipt_checks.values()),
    }


def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--plan", choices=["codex","opencode","claude"])
    ap.add_argument("--workspace", default=".")
    ap.add_argument("--prompt", default="Summarize TASK.md")
    ap.add_argument("--model")
    args=ap.parse_args()
    if args.self_test:
        print(json.dumps(self_test(), indent=2))
    elif args.plan:
        print(json.dumps(dataclasses.asdict(build_plan(args.plan, Path(args.workspace), args.prompt, args.model)), indent=2))
    else:
        ap.error("choose --self-test or --plan")

if __name__ == "__main__":
    main()

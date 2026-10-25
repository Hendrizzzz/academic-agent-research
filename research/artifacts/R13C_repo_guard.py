#!/usr/bin/env python3
"""Repo Guard: deterministic readiness/submission evidence for programming coursework.

Zero-dependency prototype. It never submits work or mutates the repository. It runs
manifest-declared checks, records their provenance, and only reports `submitted`
when a separate receipt matches the current commit and declared submission mode.
"""
from __future__ import annotations
import argparse, datetime as dt, json, pathlib, platform, subprocess, sys, tempfile
from typing import Any

ALLOWED_SUBMISSION_KINDS = {"push", "tag", "release", "lms_upload", "external_grader"}
ALLOWED_AUTHORITIES = {"teacher", "student", "course", "unknown"}


def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sh(args: list[str], cwd: pathlib.Path, timeout: int = 10) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=timeout, check=False)


def git_state(repo: pathlib.Path) -> dict[str, Any]:
    head = sh(["git", "rev-parse", "HEAD"], repo)
    if head.returncode:
        raise RuntimeError("not a Git repository with at least one commit")
    dirty = sh(["git", "status", "--porcelain"], repo)
    branch = sh(["git", "branch", "--show-current"], repo)
    remote = sh(["git", "remote", "get-url", "origin"], repo)
    return {
        "head": head.stdout.strip(),
        "branch": branch.stdout.strip() or None,
        "dirty": bool(dirty.stdout.strip()),
        "origin": remote.stdout.strip() if remote.returncode == 0 else None,
    }


def load_json(path: pathlib.Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        obj = json.load(f)
    if not isinstance(obj, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return obj


def validate_manifest(m: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not m.get("assignment_id"):
        errors.append("assignment_id is required")
    if not m.get("requirements_source"):
        errors.append("requirements_source is required")
    submission = m.get("submission")
    if not isinstance(submission, dict) or submission.get("kind") not in ALLOWED_SUBMISSION_KINDS:
        errors.append("submission.kind must be one of: " + ", ".join(sorted(ALLOWED_SUBMISSION_KINDS)))
    checks = m.get("checks")
    if not isinstance(checks, list) or not checks:
        errors.append("checks must be a non-empty list")
    else:
        for i, c in enumerate(checks):
            if not isinstance(c, dict) or not c.get("command"):
                errors.append(f"checks[{i}].command is required")
                continue
            if c.get("authority", "unknown") not in ALLOWED_AUTHORITIES:
                errors.append(f"checks[{i}].authority must be one of: " + ", ".join(sorted(ALLOWED_AUTHORITIES)))
    return errors


def run_checks(repo: pathlib.Path, checks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for i, c in enumerate(checks):
        timeout = int(c.get("timeout_seconds", 120))
        started = utcnow()
        try:
            p = subprocess.run(
                c["command"], cwd=repo, shell=True, text=True, capture_output=True,
                timeout=timeout, check=False,
            )
            out.append({
                "name": c.get("name") or f"check-{i+1}",
                "authority": c.get("authority", "unknown"),
                "command": c["command"],
                "started_at": started,
                "exit_code": p.returncode,
                "passed": p.returncode == 0,
                "stdout_tail": p.stdout[-1200:],
                "stderr_tail": p.stderr[-1200:],
            })
        except subprocess.TimeoutExpired as e:
            out.append({
                "name": c.get("name") or f"check-{i+1}",
                "authority": c.get("authority", "unknown"),
                "command": c["command"],
                "started_at": started,
                "exit_code": None,
                "passed": False,
                "timeout": True,
                "stdout_tail": (e.stdout or "")[-1200:] if isinstance(e.stdout, str) else "",
                "stderr_tail": (e.stderr or "")[-1200:] if isinstance(e.stderr, str) else "",
            })
    return out


def evaluate(repo: pathlib.Path, manifest_path: pathlib.Path, receipt_path: pathlib.Path | None, output: pathlib.Path | None) -> dict[str, Any]:
    manifest = load_json(manifest_path)
    errors = validate_manifest(manifest)
    if errors:
        raise ValueError("manifest invalid: " + "; ".join(errors))
    git = git_state(repo)
    checks = run_checks(repo, manifest["checks"])
    all_pass = all(c["passed"] for c in checks)
    receipt = load_json(receipt_path) if receipt_path else None
    submission_kind = manifest["submission"]["kind"]
    receipt_matches = bool(receipt and receipt.get("commit_sha") == git["head"] and receipt.get("kind") == submission_kind)
    warnings = []
    if git["dirty"]:
        warnings.append("working tree has uncommitted changes; receipt applies to HEAD, not local edits")
    if any(c["authority"] == "unknown" for c in checks):
        warnings.append("one or more checks have unknown authority")
    if receipt and not receipt_matches:
        warnings.append("submission receipt does not match current HEAD and declared submission kind")
    status = "needs_work"
    if all_pass:
        status = "submitted" if receipt_matches else "verified_not_submitted"
    result = {
        "schema": "r13c-repo-guard/v1",
        "observed_at": utcnow(),
        "assignment_id": manifest["assignment_id"],
        "requirements_source": manifest["requirements_source"],
        "repo": git,
        "environment": {"python": sys.version.split()[0], "platform": platform.platform()},
        "checks": checks,
        "submission": {
            "declared_kind": submission_kind,
            "receipt_present": bool(receipt),
            "receipt_matches": receipt_matches,
            "receipt": receipt,
        },
        "status": status,
        "warnings": warnings,
    }
    if output:
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def selftest() -> None:
    with tempfile.TemporaryDirectory() as td:
        repo = pathlib.Path(td)
        sh(["git", "init", "-q"], repo)
        sh(["git", "config", "user.email", "test@example.invalid"], repo)
        sh(["git", "config", "user.name", "R13C Test"], repo)
        (repo / "answer.txt").write_text("42\n", encoding="utf-8")
        sh(["git", "add", "answer.txt"], repo)
        sh(["git", "commit", "-qm", "fixture"], repo)
        head = sh(["git", "rev-parse", "HEAD"], repo).stdout.strip()
        manifest = {
            "assignment_id": "synthetic-1",
            "requirements_source": "fixture://teacher-spec-v1",
            "submission": {"kind": "tag"},
            "checks": [
                {"name": "teacher-test", "authority": "teacher", "command": "python -c \"assert open('answer.txt').read().strip() == '42'\""},
                {"name": "student-smoke", "authority": "student", "command": "python -c \"print('smoke')\""},
            ],
        }
        mp = repo / "coursework.json"
        mp.write_text(json.dumps(manifest), encoding="utf-8")
        r1 = evaluate(repo, mp, None, None)
        assert r1["status"] == "verified_not_submitted", r1
        bad = repo / "bad.json"
        bad.write_text(json.dumps({"kind": "tag", "commit_sha": "0" * 40, "observed_at": utcnow()}), encoding="utf-8")
        r2 = evaluate(repo, mp, bad, None)
        assert r2["status"] == "verified_not_submitted" and not r2["submission"]["receipt_matches"], r2
        good = repo / "good.json"
        good.write_text(json.dumps({"kind": "tag", "commit_sha": head, "observed_at": utcnow(), "source": "synthetic"}), encoding="utf-8")
        r3 = evaluate(repo, mp, good, None)
        assert r3["status"] == "submitted" and r3["submission"]["receipt_matches"], r3
        manifest["checks"][0]["command"] = "python -c \"raise SystemExit(7)\""
        mp.write_text(json.dumps(manifest), encoding="utf-8")
        r4 = evaluate(repo, mp, good, None)
        assert r4["status"] == "needs_work", r4
    print("R13C Repo Guard self-test: 4/4 passed")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=".", help="Git repository path")
    p.add_argument("--manifest", default="coursework.json", help="Manifest path (absolute or relative to repo)")
    p.add_argument("--submission-receipt", help="JSON receipt observed from the authoritative hand-in surface")
    p.add_argument("--output", help="Write durable JSON evidence to this path")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        selftest(); return 0
    repo = pathlib.Path(a.repo).resolve()
    mp = pathlib.Path(a.manifest)
    if not mp.is_absolute(): mp = repo / mp
    rp = pathlib.Path(a.submission_receipt).resolve() if a.submission_receipt else None
    op = pathlib.Path(a.output).resolve() if a.output else None
    try:
        result = evaluate(repo, mp, rp, op)
    except (ValueError, RuntimeError, FileNotFoundError, json.JSONDecodeError) as e:
        print(f"repo-guard: {e}", file=sys.stderr); return 2
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in {"verified_not_submitted", "submitted"} else 1

if __name__ == "__main__":
    raise SystemExit(main())

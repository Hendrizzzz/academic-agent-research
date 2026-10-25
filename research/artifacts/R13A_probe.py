#!/usr/bin/env python3
import json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from datetime import datetime, timezone

LOCKFILES = {"uv.lock", "poetry.lock", "Pipfile.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Cargo.lock", "go.sum", "composer.lock", "Gemfile.lock"}
MANIFESTS = {"pyproject.toml", "requirements.txt", "package.json", "Cargo.toml", "go.mod", "pom.xml", "build.gradle", "build.gradle.kts"}


def run(cmd, cwd, timeout=20):
    p = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=timeout)
    return {"cmd": " ".join(cmd), "returncode": p.returncode, "stdout": p.stdout[-4000:], "stderr": p.stderr[-4000:]}


def git(cwd, *args):
    return run(["git", *args], cwd)


def init_repo(path: Path):
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q")
    git(path, "config", "user.email", "probe@example.invalid")
    git(path, "config", "user.name", "R13A Probe")


def write_base_python(path: Path, passing=True, with_lock=True):
    (path / "pyproject.toml").write_text('[project]\nname="fixture"\nversion="0.0.0"\nrequires-python=">=3.10"\n', encoding="utf-8")
    if with_lock:
        (path / "uv.lock").write_text('# synthetic lock marker for probe\n', encoding="utf-8")
    (path / ".gitignore").write_text('__pycache__/\n*.pyc\n', encoding="utf-8")
    (path / "solution.py").write_text('def add(a,b):\n    return a+b\n', encoding="utf-8")
    expected = 3 if passing else 4
    (path / "test_solution.py").write_text(
        'import unittest\nfrom solution import add\n\nclass T(unittest.TestCase):\n'
        f'    def test_add(self): self.assertEqual(add(1,2), {expected})\n\n'
        'if __name__ == "__main__": unittest.main()\n', encoding="utf-8")
    (path / ".github/workflows/ci.yml").parent.mkdir(parents=True, exist_ok=True)
    (path / ".github/workflows/ci.yml").write_text('name: ci\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - run: python -m unittest -q\n', encoding="utf-8")


def commit_all(path: Path, msg="baseline"):
    git(path, "add", ".")
    r = git(path, "commit", "-q", "-m", msg)
    if r["returncode"] != 0:
        raise RuntimeError(r)


def inspect(path: Path, requires_e2e=False):
    files = {p.name for p in path.rglob('*') if p.is_file()}
    manifest = sorted(files & MANIFESTS)
    lockfiles = sorted(files & LOCKFILES)
    devcontainer = (path / ".devcontainer/devcontainer.json").exists() or (path / ".devcontainer.json").exists()
    workflows = [str(p.relative_to(path)) for p in (path / ".github/workflows").glob("*.y*ml")] if (path / ".github/workflows").exists() else []
    action_refs = []
    workflow_lock = path / ".github/workflows/actions.lock"
    for rel in workflows:
        text = (path / rel).read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"uses:\s*([^\s#]+)@([^\s#]+)", text):
            action_refs.append({"action": m.group(1), "ref": m.group(2)})
    mutable_action_refs = [r for r in action_refs if not re.fullmatch(r"[0-9a-fA-F]{40}", r["ref"])]
    test = run(["python", "-m", "unittest", "-q"], path)
    status = git(path, "status", "--porcelain=v1")
    head = git(path, "rev-parse", "HEAD")
    upstream = git(path, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    ahead = behind = None
    if upstream["returncode"] == 0:
        counts = git(path, "rev-list", "--left-right", "--count", "@{u}...HEAD")
        if counts["returncode"] == 0:
            parts = counts["stdout"].strip().split()
            behind, ahead = map(int, parts)
    e2e_receipt = path / "demo_receipt.json"
    blockers=[]; warnings=[]
    if test["returncode"] != 0: blockers.append("tests_failed")
    if status["stdout"].strip(): blockers.append("working_tree_dirty")
    if ahead is not None and ahead > 0: blockers.append("unpushed_commits")
    if requires_e2e and not e2e_receipt.exists(): blockers.append("required_demo_evidence_missing")
    if not manifest: warnings.append("no_detected_build_manifest")
    if not lockfiles: warnings.append("no_detected_dependency_lockfile")
    if not devcontainer: warnings.append("no_devcontainer")
    if not workflows: warnings.append("no_ci_workflow")
    if mutable_action_refs and not workflow_lock.exists(): warnings.append("workflow_dependencies_not_locked")
    return {
        "head_sha": head["stdout"].strip() if head["returncode"] == 0 else None,
        "manifest": manifest,
        "lockfiles": lockfiles,
        "devcontainer": devcontainer,
        "ci_workflows": workflows,
        "workflow_lock_present": workflow_lock.exists(),
        "action_refs": action_refs,
        "mutable_action_refs": mutable_action_refs,
        "test": {"returncode": test["returncode"], "stdout": test["stdout"], "stderr": test["stderr"]},
        "working_tree_clean": not bool(status["stdout"].strip()),
        "upstream_known": upstream["returncode"] == 0,
        "ahead": ahead, "behind": behind,
        "requires_e2e": requires_e2e,
        "e2e_receipt_present": e2e_receipt.exists(),
        "blockers": blockers,
        "warnings": warnings,
        "ready_for_submission_review": not blockers,
    }


def make_remote_pair(root: Path, name: str, with_lock=True):
    bare = root / f"{name}.git"
    work = root / name
    subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
    init_repo(work)
    write_base_python(work, passing=True, with_lock=with_lock)
    commit_all(work)
    git(work, "remote", "add", "origin", str(bare))
    git(work, "branch", "-M", "main")
    git(work, "push", "-q", "-u", "origin", "main")
    return work


def main():
    root = Path(tempfile.mkdtemp(prefix="r13a-fixtures-"))
    out = {"investigated_at": datetime.now(timezone.utc).isoformat(), "fixtures": {}}
    try:
        # A: passing/clean/pushed, but weak reproducibility because no lockfile/devcontainer.
        a = make_remote_pair(root, "pass_clean_no_lock", with_lock=False)
        out["fixtures"]["pass_clean_no_lock"] = inspect(a)

        # B: tests pass but local tree has uncommitted edit.
        b = make_remote_pair(root, "pass_but_dirty", with_lock=True)
        (b / "notes.txt").write_text("uncommitted requirement note\n", encoding="utf-8")
        out["fixtures"]["pass_but_dirty"] = inspect(b)

        # C: tests pass, tree clean, but latest commit was never pushed.
        c = make_remote_pair(root, "pass_but_unpushed", with_lock=True)
        (c / "README.md").write_text("latest local milestone\n", encoding="utf-8")
        commit_all(c, "local milestone")
        out["fixtures"]["pass_but_unpushed"] = inspect(c)

        # D: tests pass/pushed but assignment says an E2E demo receipt is required.
        d = make_remote_pair(root, "pass_but_demo_missing", with_lock=True)
        out["fixtures"]["pass_but_demo_missing"] = inspect(d, requires_e2e=True)

        out["summary"] = {
            "fixtures": len(out["fixtures"]),
            "tests_passing": sum(1 for f in out["fixtures"].values() if f["test"]["returncode"] == 0),
            "ready_for_submission_review": sum(1 for f in out["fixtures"].values() if f["ready_for_submission_review"]),
            "false_ready_if_only_tests_used": sum(1 for f in out["fixtures"].values() if f["test"]["returncode"] == 0 and not f["ready_for_submission_review"]),
        }
        print(json.dumps(out, indent=2))
    finally:
        shutil.rmtree(root, ignore_errors=True)

if __name__ == "__main__":
    main()

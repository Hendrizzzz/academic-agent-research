#!/usr/bin/env python3
"""R13D synthetic repository-readiness probe.

Creates temporary Git repositories and deliberately injects common coursework failure
states. No network, credentials, school data, or third-party packages are used.
"""
from __future__ import annotations

import json, os, platform, shutil, subprocess, tempfile
from pathlib import Path


def run(cmd, cwd=None, check=True):
    p = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"command failed {cmd}: {p.stderr}")
    return p


def git(cwd, *args, check=True):
    return run(["git", *args], cwd=cwd, check=check)


def sha(cwd, ref="HEAD"):
    p = git(cwd, "rev-parse", ref, check=False)
    return p.stdout.strip() if p.returncode == 0 else None


def write_project(repo: Path, buggy=False):
    if buggy:
        code = "def divide(a,b):\n    return 0 if b == 0 else a / b\n\ndef add(a,b):\n    return a+b\n"
    else:
        code = "def divide(a,b):\n    if b == 0: raise ZeroDivisionError('division by zero')\n    return a / b\n\ndef add(a,b):\n    return a+b\n"
    (repo / "calc.py").write_text(code)
    (repo / "student_test.py").write_text(
        "import calc\nassert calc.add(2,3)==5\nprint('student-tests: PASS')\n"
    )
    (repo / ".gitignore").write_text("__pycache__/\n*.pyc\n")
    (repo / "teacher_test.py").write_text(
        "import calc\ntry:\n    calc.divide(1,0)\nexcept ZeroDivisionError:\n    print('teacher-tests: PASS')\nelse:\n    raise AssertionError('divide(1,0) must raise ZeroDivisionError')\n"
    )


def test(repo: Path, filename: str):
    p = run(["python3", "-B", filename], cwd=repo, check=False)
    return {"pass": p.returncode == 0, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}


def snapshot(repo: Path, test_receipt_sha=None, student_pass=None, teacher_pass=None, submission_receipt_sha=None):
    head = sha(repo)
    remote_main = sha(repo, "refs/remotes/origin/main")
    dirty = bool(git(repo, "status", "--porcelain").stdout.strip())
    locally_verified = bool(student_pass and test_receipt_sha == head and not dirty)
    remote_submission_ref_exact = bool(head and remote_main == head)
    teacher_verified = None if teacher_pass is None else bool(teacher_pass and test_receipt_sha == head and not dirty)
    submitted_exact = bool(submission_receipt_sha and submission_receipt_sha == head)
    return {
        "head": head,
        "remote_main": remote_main,
        "dirty": dirty,
        "student_test_pass": student_pass,
        "teacher_test_pass": teacher_pass,
        "test_receipt_sha": test_receipt_sha,
        "submission_receipt_sha": submission_receipt_sha,
        "derived": {
            "locally_verified": locally_verified,
            "remote_submission_ref_exact": remote_submission_ref_exact,
            "teacher_verified": teacher_verified,
            "submitted_exact": submitted_exact,
        },
    }


def commit_all(repo: Path, msg: str):
    git(repo, "add", ".")
    git(repo, "commit", "-m", msg)
    return sha(repo)


def main():
    root = Path(tempfile.mkdtemp(prefix="r13d-probe-"))
    try:
        remote = root / "remote.git"
        repo = root / "student"
        git(root, "init", "--bare", str(remote))
        git(root, "init", "-b", "main", str(repo))
        git(repo, "config", "user.email", "student@example.invalid")
        git(repo, "config", "user.name", "Synthetic Student")
        git(repo, "remote", "add", "origin", str(remote))

        write_project(repo, buggy=False)
        base = commit_all(repo, "initial correct solution")
        git(repo, "push", "-u", "origin", "main")
        student = test(repo, "student_test.py")
        teacher = test(repo, "teacher_test.py")
        cases = []
        cases.append({"case": "A_exact_green", **snapshot(repo, base, student["pass"], teacher["pass"], base)})

        # B: change after tests; old green receipt is stale and working tree is dirty.
        with (repo / "calc.py").open("a") as f:
            f.write("\n# untested local edit\n")
        cases.append({"case": "B_dirty_after_green", **snapshot(repo, base, True, True, base)})
        git(repo, "checkout", "--", "calc.py")

        # C: green work committed on feature branch, but submission ref main remains old.
        git(repo, "checkout", "-b", "feature")
        with (repo / "calc.py").open("a") as f:
            f.write("\n# feature branch change\n")
        feature_sha = commit_all(repo, "feature solution")
        feature_student = test(repo, "student_test.py")
        cases.append({"case": "C_wrong_branch_green", **snapshot(repo, feature_sha, feature_student["pass"], None, None)})
        git(repo, "checkout", "main")

        # D: student smoke test passes a semantically wrong implementation; teacher test catches it.
        write_project(repo, buggy=True)
        buggy_sha = commit_all(repo, "bug hidden from student smoke test")
        git(repo, "push", "origin", "main")
        student2 = test(repo, "student_test.py")
        teacher2 = test(repo, "teacher_test.py")
        cases.append({"case": "D_student_green_teacher_red_but_submitted", **snapshot(repo, buggy_sha, student2["pass"], teacher2["pass"], buggy_sha)})

        # E: correct, pushed, and green still is not evidence of hand-in.
        write_project(repo, buggy=False)
        ready_sha = commit_all(repo, "fix hidden requirement")
        git(repo, "push", "origin", "main")
        student3 = test(repo, "student_test.py")
        teacher3 = test(repo, "teacher_test.py")
        cases.append({"case": "E_green_pushed_not_submitted", **snapshot(repo, ready_sha, student3["pass"], teacher3["pass"], None)})

        # F: a prior submission receipt points to old SHA after a newer push.
        with (repo / "calc.py").open("a") as f:
            f.write("\n# post-submission improvement\n")
        newest = commit_all(repo, "post-submission improvement")
        git(repo, "push", "origin", "main")
        student4 = test(repo, "student_test.py")
        teacher4 = test(repo, "teacher_test.py")
        cases.append({"case": "F_old_receipt_after_new_push", **snapshot(repo, newest, student4["pass"], teacher4["pass"], ready_sha)})

        out = {
            "probe": "R13D_repo_readiness_probe",
            "network_used": False,
            "school_data_used": False,
            "environment": {
                "python": platform.python_version(),
                "platform": platform.platform(),
                "git": run(["git", "--version"]).stdout.strip(),
            },
            "cases": cases,
            "summary": {
                "count": len(cases),
                "false_safe_if_green_means_submitted": sum(1 for c in cases if c["student_test_pass"] and not c["derived"]["submitted_exact"]),
                "false_safe_if_push_means_submitted": sum(1 for c in cases if c["derived"]["remote_submission_ref_exact"] and not c["derived"]["submitted_exact"]),
                "student_green_teacher_red": sum(1 for c in cases if c["student_test_pass"] and c["teacher_test_pass"] is False),
            },
        }
        print(json.dumps(out, indent=2))
    finally:
        shutil.rmtree(root, ignore_errors=True)

if __name__ == "__main__":
    main()

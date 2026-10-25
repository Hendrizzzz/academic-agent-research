# Publish this starter as a new private repository

**Destination:** `Hendrizzzz/academic-agent` — **PRIVATE**, fresh Git history, **no research archive**.

This file is a fallback for the case where a connected browser's GitHub sign-in is unavailable. It is not a requirement for the academic application itself.

## Option A — Finish with a browser assistant

Reconnect a signed-in GitHub browser profile. Create `Hendrizzzz/academic-agent` as a **private** repository (empty or with only an initial README). Copy the **file tree** of the `application-starter` branch, not its ancestry, and commit to the new repo. Verify privacy and file content. Once published, the new repo is the **only authoritative source of app specifications**; keep the research repo and this staging branch historical.

## Option B — Publish from GitHub CLI on Windows (PowerShell)

Prerequisites: Git and GitHub CLI (`gh`) installed, and `gh auth login` completed on your own computer.

Run in a working directory where you want the new repository folder:

```powershell
git clone --branch application-starter --single-branch --depth 1 https://github.com/Hendrizzzz/academic-agent-research.git academic-agent
Set-Location academic-agent

# CRITICAL: do not carry research Git history into the application repo.
Remove-Item -Recurse -Force .git

git init -b main
git add .
git commit -m "Initialize autonomous Academic Agent application"

# Creates a PRIVATE GitHub repo and pushes the fresh, clean main branch.
gh repo create Hendrizzzz/academic-agent --private --source=. --remote=origin --push
```

If the repository already exists, do **not** try to create it again. Instead, after the fresh local commit:

```powershell
git remote add origin https://github.com/Hendrizzzz/academic-agent.git
git push -u origin main
```

For the already-existing-repo case, first ensure its `main` is empty/no README commit, or reconcile that initial commit normally; **never force-push unknown work**.

## Verify before beginning development

- New repository's GitHub **Settings / General** (or repository page) confirms PRIVATE.
- Active `main` contains the approved PRD, SDD, TDD, Decisions, implementation handoff, sanitized reconnaissance and concise source/UX guide.
- `context/CLASSROOM_RECONNAISSANCE.md`, `research/`, `results/`, `run-log/` and the research manifest are **not present**.
- `git log` begins with **Initialize autonomous Academic Agent application**; there is no inherited research history.
- `docs/BUILD_STATUS.md` correctly says the application has **not been implemented yet**.
- The old [research repo](https://github.com/Hendrizzzz/academic-agent-research) stays private and intact.

No extra hosting, credits or model subscriptions are needed to publish this private source repository.

# Claude Project Template

Stephen Lau's personal template for Claude Code projects. Not affiliated with Anthropic.

Every new code project starts here, with the rules, tests, scans and releases already wired.

## 🚀 Start a project

**One time per machine,** in WSL or Linux:

```bash
cd ~/claude-project-template && git switch main && git pull && global/install.sh
```

**Then just ask.** Start a Claude Code session in `~/projects` and say "spin up a new repo for X". Claude creates the repo from this template, protects it, and asks what you want the end result to be.

**Your rules stay current by themselves.** The install links your home folder to one clone of this repo, which updates whenever a Claude session starts. Cloud sessions fetch the latest rules from GitHub.

| When you change | Who gets it | When |
|---|---|---|
| Rules, delete guard, permissions, skills | Every project on the machine | Next session after you merge |
| Rules | Cloud sessions | Next session after you merge |
| Workflows, scripts, GitHub settings | New projects only | When they are created |

Without Claude: `~/.claude/skills/new-repo/new-repo.sh my-app --public "What it does"`

## 🏗️ Pipeline

`00-pipeline.yml` runs the steps below. Nothing ships unless every check passes, and the image that ships is the one that was scanned.

| Step | Stage | What it does |
|---|---|---|
| 01 | Every PR | Check the title, stop mass deletions |
| 02 | Source checks, in parallel | Tests, traceability, coverage to Codacy |
| 03 | | Secrets in the full git history (gitleaks) |
| 04 | | Static analysis (CodeQL, public repos) |
| 05 | | Dependency CVEs (Google OSV) |
| 06 | | OWASP Top 10 rules (Semgrep) |
| 07 | Build | Build one image, scan it with Trivy, write CycloneDX and SPDX SBOMs |
| 08 | Release | Open the release PR, tag it once you merge |
| 09 | Ship | Push the scanned image to GHCR and Docker Hub, attach the SBOMs |
| 10 | Docs | Publish the README, `docs/` and changelog to GitHub Pages (public repos) |

Images build when there is a `Dockerfile` in the root. Without one, the scans still run and the SBOMs cover the source. To add a step, create the next numbered file and call it from `00-pipeline.yml`.

## 🔑 Settings per repo

| Name | Type | Needed for |
|---|---|---|
| `DOCKERHUB_USERNAME` | Variable | Docker Hub |
| `DOCKERHUB_TOKEN` | Secret | Docker Hub |
| `CODACY_PROJECT_TOKEN` | Secret | Coverage. Add the repo at codacy.com first, which also turns on its code quality checks |

All of these are optional. Without them, the pipeline skips that part and says so.

Release PRs need no token and no click to start their checks: step 08 starts them. GitHub may still show an **Approve workflows to run** button for its own duplicate runs. Ignore it.

## 🔓 Public or private

| | Public | Private, free GitHub plan |
|---|---|---|
| Branch and tag protection | Yes | No |
| CodeQL | Yes | No |
| GitHub Pages | Yes | No |
| Codacy | Free | Paid |
| Everything else | Yes | Yes |

## 🛟 If something tries to wipe the code

Each layer catches what the one before it misses.

| Layer | Where | What it stops |
|---|---|---|
| 1 | Claude guard, on your machine | Common delete and force-push commands |
| 2 | GitHub, work branches | Force pushes, so a pushed commit can't be overwritten |
| 3 | GitHub, `pr-rules` check | PRs that delete more than a quarter of the files |
| 4 | GitHub, default branch | Deletion, force pushes and anything that skips a PR |
| 5 | GitHub, release tags | Deleting or moving a `v*` tag |

A pushed commit survives a local wipe, so push often. Work that was never pushed isn't covered. A work branch can still be deleted, because merged branches are cleaned up automatically. The release-please and Dependabot branches allow force pushes, because those bots rebuild them.

## 🔕 CVEs you can't fix

Trivy ignores CVEs that have no fix yet, so an unpatched Debian base won't block you. OSV reports every one. To accept one, add it to `osv-scanner.toml` with a reason and an `ignoreUntil` date.

## 🧱 Limits

- The Claude guard catches common delete commands, not every one. The GitHub rules above are the backstop, and only exist after `scripts/setup-repo.sh` has run.
- Anyone with admin rights on the repo can change those rules, including Claude if it is signed in as you.
- In other projects, `.claude/how-stephen-works.md` is a fallback for cloud sessions that can't reach GitHub. Edit the rules here, not there.
- Tests run Python out of the box. Other languages need a line in `scripts/check.sh` that writes JUnit XML to `reports/`.
- Images are built for linux/amd64 only.
- Dependabot updates the pinned actions. The versions of gitleaks, OSV, Trivy, Semgrep and the Codacy uploader are set inside the workflow files and need updating by hand.

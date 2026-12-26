---
title: jengo-agi's AutoDeployDetector reports GitHubWorkflow (real auto-deploy) for a CI workflow whose deploy jobs are unwired echo placeholders
source: JengoWork task 449 (Coach OS board), iam-system repo
type: discovery
date_integrated: 2026-09-19
tags: [jengo-agi, auto-deploy, false-positive, iam-system, ci-cd, project-configuration]
relevance_to_jengo: Jengo uses AutoDeployType to decide whether a project's own deploy pipeline can be trusted to ship a merged fix, and whether to file a deploy-automation gap task. A false positive here means Jengo (and the owner) can believe a merge is "live soon" when nothing will ever ship it automatically.
---

# jengo-agi's AutoDeployDetector false-positives on placeholder CI deploy jobs

## Core Claims
1. `jengo-agi/Services/AutoDeployDetector.cs` classifies a project as `AutoDeployType=GitHubWorkflow` (has real deploy automation) if any `.github/workflows/*.yml` file's name OR **raw text content** contains the substring "deploy" — it never inspects whether the matched job's `run:` steps actually perform a deployment.
2. `owner/iam-system`'s `.github/workflows/ci.yml` has `deploy-staging` (develop branch) and `deploy-production` (main branch) jobs, but every step in both is a placeholder: `run: echo "Deploy to staging server"` / `run: echo "Deploy to production server"` with a comment `# Add your deployment script here`. Nothing ever reaches a real host.
3. The repo also has no `main` branch at all (develop is trunk — see `iam-system-no-main-branch-develop-is-trunk` memory), so `deploy-production`'s `if: github.ref == 'refs/heads/main'` gate can never even fire.
4. The REAL deploy mechanism for iam-system is `jengo-agi/Services/IamDeployService.cs`, a manual "Deploy" button on the JengoAGI dashboard (PR #25, task 869e6hcur) that a human or agent must explicitly trigger — `dotnet publish` → stop `IAMSystem` Windows service → robocopy → restart. It is not invoked by GitHub Actions on every push.
5. Evidence the manual path is what's actually used: the local `iam-system-base` clone's `origin/develop` HEAD (`0f138a0`, PR #117, merged 2026-09-18 11:55) matched the live deployed binary (rebuilt 2026-09-18 12:06 — 11 minutes after merge), while the local clone itself was 7 commits stale (a session/tool had pulled it days earlier and never refreshed) — someone/something manually triggered a deploy shortly after the PR #117 merge, CI did not.

## Key Concepts
- **AutoDeployType** (`jengo-agi/Services/ProjectConfiguration.cs`): `Unknown | None | BuildAgent | GitHubWorkflow`. `HasAutoDeploy()` treats both `BuildAgent` and `GitHubWorkflow` as "yes, this project deploys itself."
- **AutoDeployDetector.FindDeployWorkflow**: two-pass scan — pass 1 matches workflow FILE NAME against `{deploy, release, publish, cd}`; pass 2, if no name match, does a substring search of the whole file's raw text for "deploy" (case-insensitive). `ci.yml` fails pass 1 (its name is `ci`, not one of the hints) but passes pass 2 purely because the file's TEXT contains the word "deploy" many times, including inside comments and unwired job names.

## Key Relations
- A CI scaffold with named-but-unwired `deploy-staging`/`deploy-production` jobs (a common GitHub Actions starter-template pattern — job exists, `run:` body is a stub, "Add your deployment script here" comment) is structurally indistinguishable, under this detector, from a repo whose CI genuinely deploys.
- This is the same failure shape as a placeholder/TODO left in application code: passes a shallow presence check, fails on inspection of what the matched code actually does.

## Architecture / Mechanism
Detection order in `AutoDeployDetector.Detect()`:
1. Look for a `C:\buildagents\<repo>\` folder (the project's own scheduled build-agent convention) → `BuildAgent`.
2. Else scan `.github/workflows/*.yml|yaml` in the project's `LocalFolderPath` for a deploy-shaped workflow (name or content) → `GitHubWorkflow`.
3. Else, if a local checkout was scanned and neither matched → `None` (a real, verified gap).
4. Else (no local checkout to scan) → `Unknown`.

Step 2 is the false-positive source. It answers "does this repo's CI mention deploying" rather than "does this repo's CI actually deploy."

## Implications for Jengo
- Any project currently classified `GitHubWorkflow` should not be assumed to have working auto-deploy without checking the matched workflow file's actual job bodies — the same class of unfinished CI-scaffold placeholder (`echo "Deploy to X"`, `# TODO: wire this up`) can exist in other repos and would trigger the identical false positive.
- `AutoDeployGapTaskId`/`AutoDeployGapTaskUrl` on `MonitoredProject` never fire for a project misclassified this way — the real gap (no auto-deploy) goes permanently unflagged unless a human or a task session happens to read the workflow file directly, as this session did.
- A merged PR on a `GitHubWorkflow`-classified project should NOT be assumed "will be live shortly" — always independently verify the live deployed state (binary timestamp, running-version check, or a direct query) rather than trusting the classification as proof of freshness.

## Connections to Existing Knowledge
- [[iam-system-no-main-branch-develop-is-trunk]] — same repo, same root cause (no main branch) also breaks `deploy-production`'s branch gate independently of the placeholder-body issue.
- `jengomail-testing-failed-after-merge-no-autodeploy-diagnostic-3226.md` — a sibling case of a merged-fix-not-live diagnosis; worth cross-checking AutoDeployType there too.

## Actionable Takeaways
- Filed JengoWork task 3755 (IAM System board, list 44) with this evidence and two candidate fixes: (a) wire `ci.yml`'s `deploy-staging` job to actually call the jengo-agi deploy path instead of echoing, and/or (b) tighten `AutoDeployDetector.FindDeployWorkflow`'s content-scan pass to require the matched job body contain a real deploy action (a script/API call), not just the literal word "deploy" — not fixed inline in this session, since task 449's own scope was the IAM OAuth seeder, not jengo-agi code.
- When investigating "is X deployed automatically" for any project reporting `AutoDeployType=GitHubWorkflow`, read the matched workflow file's actual `run:` steps before trusting the classification.

## Update 2026-09-24 - fixed in task 3755 (PR #211)
The detector now parses workflow YAML and needs a real executable step in a deploy-flavoured job, so this false positive is fixed in code (live card flips to None after the next approved JengoAGI deploy + scan). See [[autodeploydetector-structural-yaml-fix-3755-replay-corpus-before-tightening-heuristic]].

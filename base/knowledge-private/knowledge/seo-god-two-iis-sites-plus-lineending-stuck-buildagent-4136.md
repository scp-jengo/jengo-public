---
title: SEO God split-IIS-site header gap + line-ending-drift stuck build agent
source: task 4136 (SEO God, JengoWork board 5)
type: discovery
date_integrated: 2026-09-30
tags: [seo-god, iis, security-headers, deploy-pipeline, build-agent, git, line-endings]
relevance_to_jengo: two independently-confirmed root-cause classes worth recognizing fast on any IIS-hosted .NET app or any repo with its own scheduled build-agent clone
---

# SEO God: split-IIS-site header gap + line-ending-drift stuck build agent

## Core Claims

1. A backend middleware fix can be fully live and correct while a user-visible symptom it was meant to solve stays broken indefinitely, because the request never reaches that backend process at all — a second, separate IIS site answers it instead.
2. A build-agent's own local git working clone can silently drift into a "dirty" state that blocks every future sync/deploy, while `git diff --stat` alone makes it look like real, unreviewable uncommitted work (tens of thousands of changed lines) rather than the actual problem: a pure line-ending flip with zero real content difference.
3. Neither failure produces a loud error anywhere a normal check would look — `build-status.json` was stale for 12 days and a naive read of it said nothing was wrong (it just never updated), and `curl -sI` on the live homepage showed no clue that a *different* IIS site was handling that specific path.

## Key Concepts

- **Split-site IIS topology:** the product is served by two separate IIS sites sharing one domain: a public frontend site (serves the SPA/static files directly from disk) and an internal API site (the actual ASP.NET Core backend). The frontend's own `web.config` reverse-proxies only a few API-style path prefixes to the backend via URL Rewrite; every other path (home, login, dashboard, prerendered marketing pages) is answered directly by IIS from static files on disk and never touches the backend process.
- **Line-ending-only working-tree drift:** a build agent's local clone had every tracked `.cs`/`.json`/`.md` file it had recently touched (37 files) rewritten with different line endings than what's committed, with `core.autocrlf=false` in both the local and global git config — the mechanism that flipped them was not identified, only that `git diff --stat -b` (ignore-whitespace) came back completely empty, proving zero real content difference.

## Key Relations

- A middleware/header/logic fix registered in `Program.cs` only wraps responses that process itself answers — it says nothing about which URL paths are ever routed to that process in a split-site or reverse-proxy deployment. "Registered first so it wraps every response" is a claim about the ASP.NET Core pipeline, not about the IIS topology in front of it; the two can silently diverge, and the code comment asserting the broader claim had gone unchallenged since the original PR (#855, task 1669) shipped.
- `git status --short` reporting a file as modified is not evidence of real uncommitted work — `git diff --stat -b` (or `-b`/`--ignore-space-change` on a per-file diff) is the cheap, decisive test for "is this dirty state real or just line-ending noise" before deciding whether resetting it is safe.
- A Windows Scheduled Task showing `State: Ready` and a recent `LastRunTime` with `LastTaskResult: 1` (or any non-zero) every ~10 minutes for days is a *running-but-failing* loop, not a stopped/disabled one — `Get-ScheduledTaskInfo` is the one-command check that distinguishes "hasn't tried" from "keeps trying and failing silently," and the failure reason is almost always in the invoked script's own stdout, not in Task Scheduler's history.

## Architecture / Mechanism

Confirmed diagnostic sequence for the split-site gap:
1. `curl -sI` on the live homepage vs. a live API route under the same domain — if headers differ between the two, more than one process/site is answering requests on that domain.
2. `DEPLOYMENT.md`/deploy scripts named an "IIS Site (API)" and "IIS Site (frontend)" as two separate entries with distinct physical paths, confirming the split before touching any code.
3. `frontend/public/web.config`'s own `<rewrite>` rules listed exactly which path prefixes proxy to the backend — everything else is the frontend site's own responsibility, including any security headers.

Confirmed diagnostic sequence for the stuck build agent:
1. `python <build-agent-script>` run interactively showed the real failure inline: `git checkout` refused because of "local changes that would be overwritten," listing ~30 files.
2. `git diff --stat` on those files showed enormous, exactly-symmetric insertion/deletion counts per file (e.g. `148 +- 148 -`) — the tell for a line-ending flip, not real edits.
3. `git diff --stat -b` (ignore whitespace) on the same set returned nothing at all — confirmed zero real content difference, making `git checkout -- .` safe.
4. Re-running the build agent script after the reset completed a full backend+frontend build, full test suite, deploy, and smoke check successfully — the fix was that single `git checkout -- .` call, not anything deploy-script-specific.

## Implications for Jengo

- Whenever a task's own Done-when/description says a prior related fix (in this case task 1669/PR #855) "should have already worked" but a live curl still shows the symptom, check for a split-process/split-site topology before assuming the fix is broken or the deploy failed to run — the fix can be perfect and simply never reached.
- Before diagnosing a stuck/stale scheduled build agent as "hasn't run" or reaching for a deploy-script-specific theory, run `Get-ScheduledTaskInfo` for `LastRunTime`/`LastTaskResult`, and if it's running-but-failing, run the invoked script directly and read its own stdout — the actual error is usually immediate and specific (here: a plain git-checkout-blocked-by-dirty-tree message).
- Before resetting ANY dirty git working tree to unblock a stuck process (a build agent's clone, a stray local checkout), always run the ignore-whitespace diff first (`git diff --stat -b` / `git diff -b`) to distinguish "real uncommitted work I'd destroy" from "line-ending noise safe to discard" — this is the same discipline `jengo-integration.md`'s Phase 7 already mandates for shared meta-repos, extended here to a build-agent's own working clone, which is a different kind of shared/fragile state (a scheduled process's only checkout, not a multi-session shared clone) but deserves the same "prove it's safe before discarding" bar.

## Connections to Existing Knowledge

- Extends `jengo-knowledge-private/knowledge/live-symptom-traces-to-stuck-deploy-pipeline-not-missing-code-869enmgj9.md` (the "5g" pattern in `BuildTodoTaskPrompt`) with a second, distinct root-cause class for the same symptom shape (live bug looks unfixed, fix is actually fine) — that doc's case was an unrelated test-gate regression blocking deploy; this one is the build agent's own local git state blocking its own sync step, one layer earlier in the pipeline.
- Related to `jengo-knowledge-private/knowledge/seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` for this repo's separate, still-current gh-auth-per-account workaround (vault entry) needed to open/merge any PR here.

## Actionable Takeaways

- On any IIS-hosted .NET app with a separate reverse-proxy/static site in front of the API, always verify a "wraps every response" middleware claim against the actual deployed topology (`DEPLOYMENT.md`, the frontend site's own web.config rewrite rules) before trusting the code comment.
- On any repo with its own `C:\buildagents\<repo>\` scheduled task, if `build-status.json` is stale by more days than its own deploy cadence would predict, run `Get-ScheduledTaskInfo -TaskName <name>` and, if it's failing silently, run its script directly and read stdout rather than assuming the schedule itself is broken.
- `git diff --stat -b` (empty output) is the fast, safe test before any `git checkout -- .` / working-tree reset on a clone you don't want to destroy real work in.

---
title: jengo-cloud-workspace — foundation PR bundles sibling tasks; dev-VPS deploy is a manual copy, not CI/CD
source: JengoWork task 1157 (Minimaal klantportaal + onboarding-flow bouwen), 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [jengo-cloud-workspace, pr-convention, deploy, dev-vps, worktree, multi-user]
relevance_to_jengo: repo-specific but the two conventions it documents are structural traps for
  any future TODO/review session on this repo, and the "PR bundles siblings" pattern is a
  reusable exception to the default one-PR-per-task rule worth recognizing elsewhere.
---

# jengo-cloud-workspace: foundation PR + manual dev-VPS deploy

## Core Claims

1. `<github-org>/jengo-cloud-workspace` PR #1 (`feature/foundation` → `develop`) is a deliberate
   **foundation PR that bundles multiple sibling JengoWork task IDs** (its own body lists
   #1152, #1155, #1156, #1157, #1158, #1159, #1167) rather than following the usual
   one-PR-per-task convention. Prior sessions working task 1157 pushed their commits directly
   onto this same open, non-draft PR across several days — that is the established convention
   for this repo, not a violation of it.
2. The "dev-VPS" referenced throughout this repo's docs **is this same
   orchestration host** (see [[dev-server-bugcheck-0x1a-3f-crashes-not-windows-update]] sibling
   memory `dev-server-ip-is-localhost.md`) — confirmed again here via
   `Get-NetIPConfiguration`-independent evidence: the live production copy lives locally at
   `C:\jengo-portal\`, IIS site `JengoVPS-MCP` reverse-proxies `/workspace/` to it, and multiple
   real per-user Node backends (one per pilot user, with real emails in `workspace-map.json`) run as actual
   Windows processes on this box right now.
3. **The live deploy at `C:\jengo-portal\` is a manual copy of the git branch content, not an
   automated pipeline.** Confirmed by diffing `C:\jengo-portal\{server.js,router.js,index.html}`
   against `origin/feature/foundation`'s `portal/` tree: byte-identical modulo CRLF/LF. Pushing a
   commit to `feature/foundation` does **not** by itself update `C:\jengo-portal\` — a human (or
   a future task) still has to copy the changed files over and restart the affected backend
   task(s)/processes. A session that pushes a PR commit and then assumes the live pilot users are
   immediately running the new code is wrong; verify by diffing the deployed copy, don't assume.
4. `C:\jengo-portal\workspace-map.json` and the per-user `start-backend-<name>.cmd` files are
   **local-only, correctly gitignored config holding live routing/PII** (real emails → Windows
   accounts → ports) — they are not meant to be in git and must never be committed or overwritten
   carelessly. They are also valuable ground truth: cross-referencing a "test persona" name in a
   task description (e.g. "a team member-profiel") against this file resolves it to a real teammate
   (Windows user `a team member`), same pattern as earlier persona lookups.

## Implications for Jengo

- Before opening a new PR for a task in this repo, always run the TOPIC-KEYWORD / merged-PR-ID
  sweep from the standard TODO protocol — if it surfaces PR #1 (or any future foundation PR)
  already covering the task's number in its body, push to that branch instead of opening a
  competing one-task PR.
- Never conclude a change is "live for the pilot users" from a successful `git push` alone on
  this repo. Diff `C:\jengo-portal\` against the pushed branch (or ask/flag for someone to
  redeploy) before claiming the live acceptance criteria are met.
- Treat `C:\jengo-portal\workspace-map.json` and `start-backend-*.cmd` as read-only ground truth
  for "who is this test persona really" and "which port/backend serves them" — do not regenerate
  or overwrite them from the repo's tracked config.
- A throwaway local instance (`JENGO_NO_AUTH=1`, a scratch `JENGO_PORTAL_PORT`) is the safe way
  to Playwright-verify portal UI changes without touching the live multi-user deployment or its
  running backends — kill only the exact spawned PID afterward (this host runs dozens of
  unrelated `node.exe` processes; never image-name-kill).

## Connections to Existing Knowledge

- [[dev-server-ip-is-localhost]] (memory file `dev-server-ip-is-localhost.md`)
- [[gh-pr-list-open-state-false-empty-crosscheck-worktree]] — same "check for prior work before
  assuming a clean slate" family, this is the same idea applied to a *deploy* rather than a PR.
- [[csp-nonce-hardening-handrolled-node-http-server]] — the technical hardening recipe used in
  task 1481/PR #6.

## Update 2026-09-05 (task 1596, PR #14 — review session)

The stack is now 7 deep: #1 (foundation) ← #5 (admin-user-management) ← #8 ← #10 ← #12 ← #13
(task/1480-audit-log) ← **#14** (task 1596, admin CSRF Origin-check). `gh pr view 14` reported
`baseRefName: feature/foundation` — not `task/1480-audit-log`, the branch #14's own PR body says
it was actually opened against — because GitHub auto-retargets an open PR's base to its base's own
base every time an intermediate PR in the chain merges (and #5/#8/#10/#12/#13 had all merged by
review time). Don't read a stacked PR's live `baseRefName` as "what this PR is actually reviewing
on top of" without also reading the PR body/description for the real intended base — the live
field only reflects how much of the stack has already collapsed, not the PR's own design intent.

PR #14 was already MERGED (by the `<github-org>` bot account, zero recorded GitHub reviews) by the
time this review session started, with no ClickUp comment documenting the merge — consistent with
this repo's task-1481-era pattern of PRs advancing without an explicit review trail. Independent
re-verification (fresh `gh repo clone` + `npm test` against the exact merged commit) confirmed all
25 tests passing (9 new CSRF + 16 pre-existing) and the diff correctly implements the task's
Origin/Referer exact-match, fail-closed check ahead of the `/admin/*` provisioner proxy.

## Update 2026-09-07 (task 1478, PR #7 — review session)

`feature/foundation` was synced into `develop` once via PR #19 (2026-09-05, 20:32 UTC — see the
sibling memory `jengo-cloud-workspace-foundation-pr-manual-deploy.md`'s "Update 2026-09-05 later
same day"), but that sync was **not a one-time terminal event** — `feature/foundation` kept
advancing afterward as the repo's live stacking base (PR #7/task 1478 and PR #6/task 1481 both
branched from it after the sync, and 9 more sibling PRs merged into it in the following two
days: #8-#18 per its own history). A PR opened against `feature/foundation` before an EARLIER
sync can look perfectly fine at open time, then silently drift 40+ commits behind `develop`
while sitting in review, because nothing re-checks the base branch's own freshness against
`develop` until someone tries to merge. Confirmed 2026-09-07: PR #7 (`feat/1478-session-persistence`,
opened 2026-09-05 off `feature/foundation` at commit `870a27a`) was 43 commits behind `develop`
and 2 behind `feature/foundation` itself by review time — `feature/foundation` and `develop` were
themselves only 2 commits apart (i.e. still nearly equivalent), but the PR's OWN branch point was
stale relative to both.

**Rule for future review sessions on this repo:** before reviewing any PR here, run
`gh api repos/<github-org>/jengo-cloud-workspace/compare/develop...<PR-head-sha>` regardless of what
the PR's declared base branch is or how recently a "foundation synced into develop" event was
recorded elsewhere — a past sync event tells you `feature/foundation`≈`develop` at THAT date, not
now. If behind_by is large, retarget the PR to `develop` (`gh pr edit <N> --base develop`,
required by this org's own BASE-BRANCH GATE anyway) and merge `origin/develop` into the PR branch
locally rather than trying to merge the PR as-is.

Resolving that merge on `portal/server.js` was non-mechanical: the branch introduced a new
detached-session-host architecture (replacing the in-process `node-pty` `Map` with per-session
child processes + named pipes + disk scrollback), while 8+ sibling PRs had landed on `develop` in
the meantime adding features that lived inside the SAME functions being restructured (a `codex`
session kind in the shell-spawn switch, onboarding's `rcDetected` check against the session map,
vault-backed `SESSION_SECRET` loading in the startup bootstrap, and — the one that would have
been silently lost — a task #1480 session-end audit `console.log` inside the old `pty.onExit`
callback, which had no direct equivalent in the new architecture's `attachConn`/`TYPES.EXIT`
handler until it was deliberately ported there). None of these were flagged by any conflict
marker overlap for the codex/onboarding/secrets pieces (they landed in code regions the new
branch didn't touch) — only the audit-log line was inside an actual conflict hunk, and it would
have been easy to resolve that hunk by just picking "the new architecture's side" without
noticing the old side's `console.log` had no replacement. Same class of risk as this checklist's
own ADJACENT-FIX-REGRESSION / REFACTOR-VS-CONCURRENT-FEATURE-ADDITION checks, just concretely
recurring on this file: whenever resolving a `portal/server.js` conflict here, explicitly diff
the develop side against the merge-base for every function touched and check each addition has a
home in the merged result, not just each deletion.

Live-verified the actual Done-when scenario (portal hard-kill via `taskkill /F` on the exact
spawned PID, not an image-name kill; session-host process left running; portal restart;
confirmed the `[herverbonden]` reattach log, full scrollback replay, and that the reattached
shell was the same live process) against the post-merge commit on a scratch `JENGO_NO_AUTH=1`
instance — reusing the exact technique this doc's own Implications section already recommends.

## Update 2026-09-05 (task 1481, PR #6)

The stack-on-`feature/foundation` convention is now well established (5 sibling PRs deep: #1
foundation itself, #2 task 1167 docs, #3 task 1158 knowledge-starter — merged, #4 task 1157
onboarding, #5 admin-user-management, #6 task 1481 security hardening). A new task in this repo
should default to a new branch stacked on `feature/foundation`, not a fresh branch off `develop`
(which only has the initial commit) or direct commits onto `feature/foundation` itself (that
older sub-pattern was only ever used for sibling tasks of #1157 itself, not for unrelated new
scope). Task 1481 also surfaced a real cross-branch constraint worth remembering: PR #5
(admin-user-management) adds `portal/admin.html` + `portal/provisioner.js`, which do **not**
exist on `feature/foundation` yet — a task whose scope touches "the admin API" cannot fix it
from a `feature/foundation`-based branch without either waiting for #5 to merge or writing
directly into someone else's open, actively-reviewed PR branch (risk of collision). Prefer:
review the code on the sibling branch read-only, leave a PR review comment, and file a follow-up
ClickUp task so the finding survives even if the sibling PR merges/closes before it's addressed.

## Update 2026-09-07 (task 1481, PR #6 — review session, second confirmed retarget)

The retarget-and-merge rule from the task-1478 update above fired a second time, independently,
on this same PR: by review time `feature/foundation` was 4 commits behind `develop` with 0 ahead
(a pure subset — the PR #7/task-1478 sync had already folded it in), while PR #6's own branch was
45 commits behind `develop`. Retargeted to `develop`, got `CONFLICTING`, merged `origin/develop`
into the branch locally, resolved. Two real, non-trivial hunks in `portal/server.js` — same file,
same class of problem the task-1478 update already documented (the new
detached-session-host architecture living right next to unrelated sibling additions): one hunk
had this task's own new `securityHeaders()`/rate-limiter code directly adjacent to the OLD,
now-fully-superseded in-process `spawnFor`/`pty` session code, which needed dropping wholesale
(not merging) in favor of `develop`'s session-host model; the other was a simple two-branch
addition (richer JSON `/healthz` + a new `/welcome` deeplink from task #1477) that only needed
`securityHeaders()` spliced onto the redirect for consistency. `portal/router.js` had its own
hunk: this task's header-hardening additions were textually adjacent to a since-landed `/admin/*`
CSRF-guarded provisioner proxy (task 1596) — confirming that task 1596, filed as a deferred
finding by this very PR's own security-review report, had already been implemented and merged
into `develop` independently by the time this PR was reviewed (validated live afterward: task
1596 was already in `testing`). Re-verified post-merge with a live scratch instance
(`JENGO_NO_AUTH=1`) — headers/nonce present and matching, rate-limiter 429s past threshold,
session create/list/delete round-tripping through the merged-in session-host model — before
merging. Net effect: this repo's "always re-check `compare/develop...<head>` regardless of
declared base" rule should now be treated as a standing procedure for every PR here, not a
one-off lesson from PR #7.

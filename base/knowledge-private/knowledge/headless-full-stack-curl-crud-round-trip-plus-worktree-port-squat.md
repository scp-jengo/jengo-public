---
title: Headless full-stack CRUD round-trip verification (self-registration), and the shared-worktree port-squat trap that ambushes it
source: task 869cf620x (seo-god, Automated Technical SEO Audit with Fix-It Actions, PR #623)
type: pattern
date_integrated: 2026-08-03
tags: [verification, headless-orchestration, no-browser-mcp, local-dev, worktree, port-conflict]
relevance_to_jengo: extends the existing "verify without a browser in headless orchestration" pattern family with a new variant (full backend CRUD cycle, not just an auth gate or a JSON contract), and documents a concrete false-positive trap in the shared multi-worktree dev machine that can silently invalidate that verification.
---

# Headless full-stack CRUD round-trip verification, and the worktree port-squat trap

## Core Claims

1. When a feature is backend-heavy (a full create → background-job → poll → read → export
   cycle) rather than a pure JSON-contract render or an auth gate, self-service registration
   + a real live target is a legitimate, strong substitute for a browser check — often
   *stronger* evidence than a click-through, because it proves the real HTTP pipeline, real
   DB writes, real background-job execution, and real external-target behavior, not just
   that a component renders given mocked props.
2. On this machine, many ClickUp tasks against the same repo run concurrently as separate
   git worktrees, and their local dev backends can be *already running* on the project's
   default dev port when you start yours. A health-check curl succeeding does NOT prove it
   hit *your* build — it may have hit a sibling worktree's leftover process.
3. These two claims compose: without checking who owns the port first, a "verified" claim
   built on curl output can be verifying nothing.

## The verification pattern (concrete steps)

For a task like "technical SEO audit" (create an AuditRun via a Hangfire job, poll status,
read results, export a PDF) with no Playwright/browser MCP tool available:

1. Read the auth setup used by the project's own E2E tests (e.g. `auth.setup.ts`) to find
   the *self-service* registration endpoint and payload shape — don't hand-fabricate a JWT.
2. Start the real backend locally against a throwaway/dev DB (SQLite in this case).
3. `POST /api/auth/register` with a disposable test email → real access token.
4. Create whatever parent resource the feature needs (here: a `Website` row) via the real
   API, not a direct DB insert — this also proves that endpoint works.
5. Drive the feature's real endpoints in sequence with that token: start the job, poll
   status to completion, fetch results, exercise every side-endpoint the task's DoD lists
   (history, per-run comparison, fix-it, PDF export).
6. Point the crawl/audit at a real, small, stable external target (`https://example.com`)
   so the checkers exercise real HTTP/TLS/HTML, not a mock — and sanity-check the returned
   issues against what you know is actually true about that target (e.g. example.com
   genuinely has no HSTS/CSP headers, no robots.txt, no canonical tag — the audit finding
   exactly those five issues and nothing else is strong positive evidence, not a fluke).
7. State plainly in the verification comment that pixels/interactions were not visually
   confirmed — this is an HTTP-level round trip, not a browser check.

This is a new sibling to the existing headless-verification family documented in
`jengo-system-private/CLAUDE.md` under "Browser MCP / Playwright":
- `signalr-hub-auth-verify-via-negotiate-endpoint-no-browser-needed.md` (pure auth gate)
- `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md` (JSON
  contract driving a simple conditional render)
- `wp-live-role-capability-verify-via-rest-no-ssh-no-cli.md` (capability gate via REST oracle)

Those three all verify a single mechanism (a gate, a contract). This pattern is for
verifying a *whole feature's* real behavior end-to-end when the feature is mostly backend
logic and the frontend is a thin, already-unit-tested consumer of it.

## The port-squat trap (what nearly invalidated it)

This machine keeps many worktrees of the same repo (`seo-god`) checked out at once, one per
ClickUp task, each potentially run locally by a different concurrent orchestration session.
`ASPNETCORE_URLS`/`launchSettings.json` for a project defines one canonical default dev port
(here `http://localhost:5104` for the SEO God backend, with the frontend's vite proxy
hard-coded to that same port). Nothing prevents two different worktrees from both trying to
bind that same port.

What happened here: `dotnet run` against *this* task's worktree crashed on startup with
`Failed to bind to address http://<ip-address>:5104: address already in use` — but a `curl
http://localhost:5104/api/health` immediately before that had returned a healthy 200. The
200 was real, but it came from `seo-god-869e8prdh-api-keys`'s backend process (PID
confirmed via `Get-CimInstance Win32_Process -Filter "ProcessId=<pid>" | Select
CommandLine`), a completely different worktree for a different task, left running from
another session. Trusting that health check would have meant "verifying" this task's new
`/api/audit/*` endpoints against code that doesn't contain them at all.

**Rule:** before treating a local health-check curl as verification of *your* worktree's
build, confirm which process actually owns the port:
```powershell
Get-NetTCPConnection -LocalPort <port> -State Listen |
  Select-Object -ExpandProperty OwningProcess |
  ForEach-Object { Get-CimInstance Win32_Process -Filter "ProcessId=$_" | Select CommandLine }
```
If the `CommandLine` path doesn't contain your worktree's directory name, the port is
squatted — pick a free port instead (`ASPNETCORE_URLS=http://localhost:<free-port>
dotnet run --no-launch-profile`), re-verify with `Get-NetTCPConnection` that nothing else
is listening there first, and skip the frontend's vite-proxy layer entirely for this kind
of API-level verification (curl the backend port directly with a Bearer token).

Do **not** kill the process squatting the default port — it is very likely another live
session's work-in-progress server, not an orphan; killing it can destroy someone else's
in-flight verification.

**When it IS safe to kill:** confirmed 2026-08-09, task 44 (taskmanager, per-board access
control review) — a second, independent occurrence of this exact trap, in a different repo
and a more dangerous direction: verifying a *security/access-control* feature against the
wrong binary. `Get-Process -Id <pid> | Select Path`/`wmic process ... get CommandLine`
showed the squatting process running from `%TEMP%\tm-verify-c8bec35\...\TaskManager.Api.exe`
— a name-tagged disposable verification checkout, built from commit `c8bec35`, three commits
*before* the commit under review. That combination (temp-dir name explicitly says
"verify"/build-tag, AND the commit it was built from is confirmed superseded/already-merged
in the current repo history) is a reliable "this is a completed session's leftover, not a
live sibling's in-flight work" signal, distinct from the general port-squat case where the
other worktree's task could still be genuinely in progress. Only kill under that specific
combination — a squatting process whose commit is still current/unmerged, or whose directory
doesn't self-identify as disposable, should still be left alone and given a free port instead
per the rule above. Testing the ungranted-user case against that stale pre-feature binary
made every board look wide open to every user; restarting from the actual reviewed commit's
own build (confirmed via the same CommandLine check) reproduced the intended 404s/filtering
correctly. Had this gone unnoticed, an otherwise-correct, fully-tested access-control PR
would very plausibly have been sent back with a fabricated "access control doesn't work at
all" CHANGES REQUESTED finding — the port-squat trap can poison a review verdict in the
*safe-looking-broken* direction, not just waste a verification cycle. See
`taskmanager-board-access-control-44-review.md` in the memory index.

## Addendum (2026-08-09, JengoWork task 39) — find which commit is actually deployed before verifying, on the victim side of a port-squat kill

A third occurrence of this trap, and from the *other* side of the task-44 kill documented
above: task 39 (also taskmanager) had 2 prior the owner testing-failed → fix → redeploy rounds
with no PR (direct-to-main repo), and by review time 3 more commits had landed on `main`
(including task 44's own BoardAccess commit) that were not yet deployed. Reviewing `HEAD`
would have reviewed code the owner can't see yet; reviewing "did the fix I can read in the
diff get deployed" needed proof, not the AGENT_PROGRESS narrative's say-so.

**Technique:** `curl -s https://<site>/ | grep -oE '/assets/[a-zA-Z0-9._-]+\.(js|css)'` reads
the live index.html's Vite-content-hashed asset filenames. `git worktree add` each candidate
commit (the one AGENT_PROGRESS.md claims was deployed, and `HEAD`), `npm run build` each, and
diff the resulting hash against the live one — whichever matches is *provably* what's running
right now. Confirmed here: `HEAD` produced a different hash than production; the commit
AGENT_PROGRESS.md named as deployed matched exactly. Then `git log --oneline -- <files the
fix touched>` between that commit and `HEAD` confirms whether any of the newer, undeployed
commits would have changed the behavior under review — if none do, verifying at the deployed
commit is safe and representative even though `main` has moved on.

**The kill, from the victim's side:** mid-verification, this session's own `tm-verify-c8bec35`
worktree process — cited by name above as the process the task-44 review session correctly
judged safe to kill — was in fact killed while still in use (this session had already
finished 2 of 3 planned Playwright passes against it, but was mid-way through a 3rd). No
crash appeared in *this* session's own server log; the symptom was previously-working
API calls suddenly 401ing, then returning a different session's board data
(`QA Verify Board` / `Clean Access Test`, recognizable from task 44's own verification data)
once another process took the freed port. The kill was net-correct per the discriminator
above (temp-dir self-identifies as disposable, commit already superseded) and did not
invalidate this session's two completed passes — but the 3rd (folder-delete re-parenting)
had to fall back to static code review instead of a live click-through. Two real,
independent sessions converging on the same trap from opposite sides in one afternoon is a
strong signal this is a live, recurring risk on this host, not a one-off.

**Gotcha while driving taskmanager's Sidebar with Playwright:** `Sidebar.tsx`'s row `⋯`
action buttons are deliberately `.tree-row .tree-action { visibility: hidden; }` /
`:hover { visibility: visible; }` (declutter until hovered) — Playwright's default
`.click()` wait retries silently for the full 30s timeout without hovering the parent row
first, producing a timeout message ("element is not visible") indistinguishable from a real
overlay-blocks-clicks bug. Always `await row.hover()` before clicking a `.tree-action` in
this app.

## Implications for Jengo

- Add this as a fourth bullet in `jengo-system-private/CLAUDE.md`'s "Browser MCP /
  Playwright" verification-pattern list, so future headless sessions reach for it instead
  of assuming a full-stack feature always needs a real browser.
- Any time a local dev server health check is used as evidence in a verification comment,
  the process-ownership check above should run first — this generalizes beyond seo-god to
  every repo in the worktree pool that has a hard-coded default dev port.

## Connections to Existing Knowledge

- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — the fallback
  when a *real* browser check is unavoidable (visual/interaction complexity); this pattern
  is for when it's avoidable.
- `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md` — the
  narrower JSON-contract-only sibling of this pattern.
- `signalr-hub-auth-verify-via-negotiate-endpoint-no-browser-needed.md` — the narrower
  auth-gate-only sibling.
- `write-tool-tmp-vs-bash-tmp-divergence.md` — a different "trusted output secretly came
  from the wrong place" trap in the same category of false-positive verification evidence.

## Actionable Takeaways

- When no browser tool is available and the feature under test is backend/API-heavy,
  default to the self-registration + real-target CRUD round trip before reaching for a
  transient Playwright install — it's cheaper and often more informative.
- Always confirm port ownership before trusting a local health-check curl as verification
  evidence on this multi-worktree machine.

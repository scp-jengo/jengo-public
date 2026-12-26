# Protocol: Deploy-Timing-Window vs. Code-Regression Check

**Created:** 2026-07-04, from ClickUp task 869dzj5ym round-2 orchestration session (PR #316).
**Purpose:** Before writing fix code for a live-reported 5xx on recently-merged/deployed work, prove whether it's a real regression or a transient deploy/app-pool-recycle artifact.

## Why this exists

A merged PR (e.g. #305 here) can be functionally correct, get deployed, and still draw a
live bug report minutes later — because the report landed inside the deploy's own
app-pool recycle window, not because the code is broken. Jumping straight to "fix the
backend" in that situation risks touching working code, widening the diff unnecessarily,
and never actually explaining what the user saw. The opposite mistake — dismissing every
live report as "just a recycle blip" — is worse: it drops real regressions on the floor.

## When to activate

A ClickUp comment (or other live-QA channel) reports a 5xx / "doesn't work" on a feature
whose PR merged and deployed recently (same day, ideally same hour), especially when the
report also mentions a *specific* failing HTTP call (method + route).

## Steps

0. **Check for a local build-agent log first.** If this session's host is itself the
   scheduled build/deploy agent's machine (e.g. `C:\buildagents\<repo>\agent.log` exists —
   confirmed present for a client-platform), read it before reaching for HTTP-only signals.
   It records, per ~10-minute poll cycle, the exact remote-HEAD commit, whether it matched
   `.last-commit`, and a pass/fail per stage (`[backend] OK`, `[deploy-backend] FAILED
   (exit 1)`, etc.) — giving you the exact minute a specific commit went live, including
   any transient failed-then-retried cycles. This is strictly more precise than inferring
   recency from bundle strings (step 2 below) and should be tried first when available.
1. **Timestamp correlation.** Convert the report's timestamp to the deploy server's
   timezone (usually UTC). Check the deployed artifacts' mtimes: the API's compiled
   `.dll`/`.exe` and, for frontend features, `index.html` + its referenced JS/CSS bundle.
   If the report lands within roughly 0-2 minutes of those mtimes, that's a strong prior
   for a recycle-window transient — but it is not proof yet.
2. **Direct live probe.** Hit the exact reported endpoint yourself, with a request shape
   that matches what the real client actually sends — not a lazy `curl -X PUT` with no
   body (which can trigger an unrelated `411 Length Required` from IIS/HTTP.sys that has
   nothing to do with the real report). Use `--data ''` or the real JSON payload, and
   check status codes with and without auth. If you get the *expected* non-5xx response
   (e.g. 401 for missing auth, 404 for a bad id), the route/DI/auth pipeline works
   end-to-end right now.
3. **Structured-log correlation.** Grep the server's request log (Serilog or equivalent)
   for the specific controller action name and the route segment across the report's time
   window — and a few days back, to rule out an intermittent-but-real bug. Zero hits for
   the action/route across that window means the request never reached the app process at
   all, which is consistent with an infra-layer 503 (recycle, reverse proxy, WAF) and
   inconsistent with an app-level exception (which the exception middleware would log).
4. **Judge, don't assume — and the diagnosis is now three-way, not two-way.** Only
   conclude "transient deploy-timing artifact" when *both* the direct probe succeeds and
   the log shows no trace of the call, AND the deploy is recent relative to the report. If
   the direct probe/bundle grep confirms the fix is live and has been for a long lead time
   (hours, not minutes) *before* the report, deploy-timing is ruled OUT, not confirmed —
   don't stop there. In that case the remaining two options are (a) a genuine regression
   (an exception, wrong status code, or evidence the call reached the app and failed —
   fix the code), or (b) a **client-side stale-session artifact**: the reporter's own
   browser tab/SPA session was never reloaded since before the deploy, so it is still
   running pre-fix JS even though the server has served the fix for a long time. Case (b)
   is diagnosable only by first ruling out (a) via clean server-side evidence, and should be
   named explicitly in the reply with a concrete fix (hard refresh / Ctrl+Shift+R, or a
   fresh/incognito window) — don't leave it as an unstated guess. See the 2026-07-18 update
   in the source knowledge doc (task 869e5hdq3) for a worked example where a 41-hour deploy
   lead time ruled out timing entirely and pointed at case (b) instead.
5. **Multi-symptom reports: split them.** A single report can bundle one transient
   symptom and one real symptom (e.g., "503" + "no tooltip"). Diagnose and resolve each
   independently. Don't let a debunked 5xx cause you to also wave off an adjacent, real
   complaint, and don't let a real adjacent complaint make you assume the 5xx must also be
   real.
6. **Say so, with evidence.** In the PR/ClickUp comment, state explicitly what was checked
   and what it showed (probe result, log grep result, timestamp delta) rather than a bare
   "couldn't reproduce." A future re-queue or reviewer needs the evidence, not the
   conclusion alone.

## Connection to existing rules

- Complements the "ITERATIVE-TESTING-FAILED OBSERVABILITY CHECK" pattern in the
  orchestration prompt (task 869ck7dvh, PRs #271/#435/#515): that pattern is about a
  report masking an observability gap; this protocol is about a report masking a
  deploy-timing artifact. Both start from the same discipline — read the evidence
  (numbers, logs, live probes) adversarially before deciding what actually needs to change.
- Complements `WORKTREE_CONCURRENT_WRITE_DETECTION.md` (also born on 869dzj5ym): that
  protocol verifies *worktree* state liveness before editing; this one verifies *deployed
  server* state before concluding a regression exists.

## Source

Knowledge doc: `jengo-knowledge-private/knowledge/deploy-timing-vs-code-regression-diagnosis.md`

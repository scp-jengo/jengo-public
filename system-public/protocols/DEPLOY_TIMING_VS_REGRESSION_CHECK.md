# Protocol: Deploy-Timing Window vs. Code Regression

**Purpose:** Before writing fix code for a live-reported 5xx on recently merged and deployed work, prove whether it is a real regression or a transient artifact of the deploy (for example an app-pool recycle).

## Why

A correct PR can be deployed and still draw a bug report minutes later, because the report landed inside the deploy's own restart window. Jumping to "fix the backend" risks touching working code and never explaining what the user saw. The opposite mistake, dismissing every live report as a restart blip, drops real regressions.

## When to activate

A comment or QA report says a feature "doesn't work" or returns a 5xx, the feature's PR merged and deployed recently (ideally the same hour), and the report names a specific failing call (method + route).

## Steps

0. **Check for a local build-agent log first.** If this host runs the scheduled build/deploy agent, its log records per poll cycle which commit was built and the pass/fail of each stage. That gives the exact minute a commit went live and is more precise than inferring from bundle strings.
1. **Timestamp correlation.** Convert the report time to the server timezone. Compare with the mtimes of the deployed artifacts (compiled API binary; for frontend features, `index.html` and its referenced bundle). A report within about 0-2 minutes of those mtimes is a strong prior for a restart-window transient, but not proof.
2. **Direct live probe.** Call the exact endpoint yourself with a request shape that matches the real client (not a body-less request that triggers an unrelated 411). Check status codes with and without auth. An expected non-5xx answer (401 without auth, 404 for a bad id) means routing, DI and auth work end to end right now.
3. **Log correlation.** Search the server request log for the action and route across the report window and a few days back. Zero hits means the request never reached the app process (consistent with an infrastructure-level 503, inconsistent with an app exception).
4. **Judge with three outcomes, not two.** Conclude "transient deploy artifact" only when the probe succeeds, the log shows no trace, and the deploy is recent relative to the report. If the fix has been live for hours before the report, timing is ruled out, and the remaining options are (a) a genuine regression, or (b) a client-side stale session: the reporter's tab still runs pre-fix JavaScript. Diagnose (b) only after ruling out (a) with clean server-side evidence, and name it explicitly with a concrete remedy (hard refresh or a fresh window).
5. **Split multi-symptom reports.** One report can bundle a transient symptom and a real one. Diagnose each independently.
6. **State the evidence.** Say what you checked and what it showed (probe result, log search result, timestamp delta), not just "could not reproduce".

## Related

- A report can mask an observability gap just as it can mask a deploy-timing artifact. Both start from the same discipline: read the evidence adversarially before deciding what must change.
- `WORKTREE_CONCURRENT_WRITE_DETECTION.md` verifies worktree state before editing; this protocol verifies deployed server state before concluding a regression exists.

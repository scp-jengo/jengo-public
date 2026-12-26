---
title: Re-queued after "deployment is done" on board 3 - verify the live build yourself, then expect review -> testing to be blocked (deployment lane is human-only)
source: Task 5838 (TaskManager, full board phase groups overlapping), TODO dispatch 2026-10-19, PR #528 merged 2026-10-18 as 4d341f4
type: pattern
date_integrated: 2026-10-19
tags: [taskmanager, board-3, deploy-verified-gate, deployment-lane, completion-evidence, playwright, live-verification, stale-response-file]
relevance_to_jengo: any TODO/REVIEW dispatch on a merged TaskManager task that a human has just told "deployment is done"
---

# What happened

PR #528 (one CSS rule: `.phase-group { flex: 0 0 auto; min-width: auto }`) was merged and the task parked in
`feedback` with a "please deploy" ask (see taskmanager-5819-...-deploy-wait.md for why). the owner deployed and wrote
"deployment is done"; that moved the task `feedback -> todo`, which re-dispatched a TODO session. Nothing was left to
implement. The job is: prove the deploy, then get the task as far toward `testing` as an agent may.

# Live verification recipe (worked in ~5 tool calls, no code)

1. Running build is printed bottom-left of the sidebar: `v736 - 8f7192f`. Then
   `git merge-base --is-ancestor <merge sha> <that sha>` in the base repo proves the deploy covers the merge.
   (The abbreviated sha is enough for git; do not retype it by eye, copy it from the screenshot/log.)
2. Served CSS: `curl /` -> find `/assets/index-*.css` in index.html -> grep the rule. Vite minifies
   (`flex:none`, property order changes), so grep the selector block, not the source text.
3. Real board in headless Chromium: the site accepts the agent API key as an `Authorization` header, so
   `browser.new_context(extra_http_headers={'Authorization': key})` loads the SPA logged in as Jengo.
   Default board URL (`/board/<publicId>`) opens the "Needs human attention" view - click "switch to full view"
   before measuring. Measure `getBoundingClientRect` overlaps between `.lane` and `.phase-group` pairs.
   Result: 10 groups / 27 lanes, 0 overlaps at 1280 and 1600 px, group widths identical at both viewports
   (that identity is the tell that groups no longer shrink to the viewport).
   Console noise from this setup is NOT an app bug: the Authorization header is also sent to fonts.gstatic.com
   (CORS preflight fails) and a burst of requests can 429.
4. The site itself returned 503 / connection refused for ~1 minute at the start (redeploy/app-pool recycle) and the
   vault CLI returned `[-] Error: 503` into the key variable. Check `${#KEY}` and retry; do not conclude anything from it.

# The status path on board 3 after a merge

- Lane `todo` allows agents only `needs input`, `blocked`, `busy`. So `todo -> testing` and `todo -> review`
  fail with "not in the allowed transitions". Walk `todo -> busy -> review`.
- `busy -> review` and `review -> testing` each need a comment written BY THE SAME ACTOR AFTER entering the current
  lane (gate `comment`). A comment posted before the move into that lane does not count. Post one short comment per hop.
- `review -> testing` is then refused by two gates:
  * `deploy_verified`: "move the task to the deployment lane first". The `review` lane's allowed list is
    `todo, busy, feedback, testing` - `review -> deployment` is a 403 for agents. Only a human drags it there.
  * `completion_evidence` / `evidence_unverifiable`: "GitHub could not be reached" - the SERVER failed its own
    GitHub call (jengo-agi/GitHub 401 on the board record). It said "retry shortly"; three spaced retries still
    alternated between this and `deploy_verified`. Not a problem with the PR.
- The system comment "[AUTO-ADVANCE] ... advanced to 'deployment' / 'review' without re-running the handler" was
  logged twice and the status did NOT change either time. Never trust that comment; read `status.status`.
- Ending state that worked: score fields set (`implementation_confidence` 80 -> 88, own judgment), one comment with the
  literal first line `**What I need from you:** Please move this task to the deployment lane ...`, status `feedback`
  (allowed from review, does not re-queue as todo). The ask for the human is exactly one drag; after it the board
  verifies the running version and should reach `testing` by itself.

# Self-inflicted trap worth remembering

I misread a successful `busy -> review` move as "REJECTED": the PUT response file path was reused from an earlier
failed call, curl did not overwrite it (connection hiccup), and my parser printed the OLD error. The activity log
(`GET /api/items/<id>/activity`) showed the move had landed. Always `rm -f` the response file first and print
`-w "%{http_code}"`; when a result looks wrong, read the activity log, which lists every move and comment with the actor.
Also: do not put a status PUT in a retry loop that retries on a deterministic `err` body (I did, 4x, harmless but wasted).

# Related

- taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait.md
- taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order.md
- taskmanager-5713-human-view-jengo-strip-home-drilldown-review-autoadvance-deployment-claim-noop-subtask-requirement-unbuilt.md (same "advanced to deployment" no-op)

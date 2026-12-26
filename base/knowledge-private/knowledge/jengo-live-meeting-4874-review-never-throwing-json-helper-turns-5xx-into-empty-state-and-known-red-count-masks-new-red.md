---
title: jengo-live-meeting 4874 review - a never-throwing JSON helper turns every 5xx into the empty state, and "729/734, only the known crash" hid a real red test
source: JengoWork board 6 task 4874 review, <github-org>/jengo-live-meeting PR #98 (fix commit dc5ef52), 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengo-live-meeting, review, error-handling, test-baseline, e2e-isolation, deploy-gate, 4874]
relevance_to_jengo: two cheap review checks that a green-looking PR (4/4 new specs, 46/46 Playwright) can still fail
---

# 1. A helper that "never throws" changes the error contract of every caller

PR #98 added `readApi(r)` (parse the body, flag a 401 with `iam: true`, never throw) and swapped it in for `await r.json()` at
four call sites. At `loadActiveMeetings` the old code relied on the throw: a 502 (HTML) or 500 (JSON without `meetings`) made
`r.json()` or `meetings.length` throw into the `catch`, which printed "Could not load active meetings." With `readApi` the
failure became `body = {}`, `meetings = []`, and the page said **"Nothing running right now"** while meetings were live. On a
page that polls, a deploy restart (IIS 502/503) would show that every few seconds.

Check to repeat: when a diff replaces a throwing call (`r.json()`, `JSON.parse`, `fetch` without `ok`) with a helper that
swallows, read each caller's `catch` and ask what the caller shows when the answer is bad. If the catch was the error path, the
new code must re-create it (`if (!r.ok) throw ...` after the special case). Reproduce with `page.route('**/api/x', r => r.fulfill({status: 502, contentType: 'text/html', body: '<h1>Bad Gateway</h1>'}))` plus a 500 JSON variant; the PR's own specs only covered the 401 it was written for. Same family as the fail-open-empty-value check in the review prompt, but here the empty value is manufactured by the new helper.

# 2. "N/M pass, only the known crash is red" is a count, not a list

This repo has three files that crash on Windows teardown with `Assertion failed: !(handle->flags & UV_HANDLE_CLOSING)`
(api-no-store, iam-only, past-meetings-tenant-isolation; red on develop too, proved again on a throwaway develop worktree).
The PR description said "729/734, the one red file is the known crash". The real run had **four** red files: the fourth,
`test/e2e-isolation.test.js` ("no spec hard-codes a path into the real transcripts directory"), was caused by the PR's own new
spec (`path.join(tmpDir, 'transcripts')` under `os.tmpdir()` - safe, but the static guard matches the literal). Linux CI does not
have the libuv crash, so that file would have been the only red one and `deploy.yml` (unit tests gate the deploy) would have
blocked the merge.

Check to repeat: compare red tests by NAME against the known-crash list (`grep -E '^test at|^✖'`), never by count; run
`node --test test/<file>` on the suspect files and confirm their sub-tests pass. Fix here was renaming the spec's scratch
folder (`scratch-library`) rather than loosening the guard.

# Also seen (not new)

- A PR worktree here has a `node_modules` junction to the base checkout; remove only the link (`cmd /c rmdir`), never recurse.
- Merging to develop deploys: [[jengo-live-meeting-merge-to-develop-is-a-deploy-4790-review]]. 4874's own notes say "ask first",
  so the verdict was code approved + held in `feedback` for the owner's go (same shape as 4878 / PR #94).
- The TaskManager comment gate: a `review -> feedback` PUT is refused (`{"gate":"comment"}`) until the agent has posted its own
  comment on the task; post the explanation first, then the PUT with the scores.

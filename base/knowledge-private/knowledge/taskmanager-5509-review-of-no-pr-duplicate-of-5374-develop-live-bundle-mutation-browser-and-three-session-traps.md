---
title: TaskManager 5509 - reviewing a no-PR duplicate of 5374 (PR #321): what counts as evidence, plus three traps (home view hides .lane, comment gate 422 order, killed npm ci)
source: JengoWork task 5509 (board 3), REVIEW session 2026-10-14; fix = <github-org>/taskmanager PR #321 (task 5374, merge 3e3acae)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, review, duplicate-task, no-pr, playwright, scratch-instance, comment-gate, npm, windows]
relevance_to_jengo: A duplicate task has no PR to review, so the review must prove the shipped fix covers THIS description; the recipe below does that in about 40 minutes, and the three traps each cost a failed run here.
---

# The task

5509 ("keep user in same lane view after moving a task from the task detail panel") was generated from a meeting line that read task 5374's title aloud. 5374 shipped as PR #321 (editor remembers the lane it was opened on, shows "No more tasks in <lane>" instead of closing). The todo session wrote no code and moved 5509 to review. Related: [[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]].

# Evidence that closed the review (no PR, so the comment thread is a claim to falsify)

1. `gh pr view 321` -> MERGED 2026-10-13, `git merge-base --is-ancestor 3e3acae origin/develop` true. The <ci-account> token comes from `git credential fill` (the ambient `GH_TOKEN` is <ambient-account> and cannot see the repo; the keyring copy is dead).
2. The fix survived seven later PRs that touched the same two files (#295, #333, #334, #293, #292, #335, #339): `git apply -R` of the 3e3acae diff no longer applies, even with `--3way` (conflicts). Do NOT try a reverse patch for a mutation check on develop - edit one line by hand instead (`selectSiblingOrEmpty`: call `onClose()` when `remaining.length === 0`) and `git checkout --` it afterwards. Result: 4 of the 9 lane tests fail, so the tests bite. (First/middle/last-of-several already worked before the fix; only the "only task" cases discriminate.)
3. Live deploy check without a login: fetch `<internal-url>`, find the `assets/index-*.js` name, grep it for `No more tasks in` and `Geen taken meer in` (both present). `/api/version` gives the deployed sha.
4. Real browser run on a scratch instance (recipe: [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]], [[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]]): three tasks in the `draft` lane, click the first lane-transition button (`.quick-transitions button.transition`, first = "prioritization backlog") three times. Editor header stayed `draft` ("1 of 3" -> "1 of 2" -> "1 of 1"), the last move showed "No more tasks in draft", Close returned to the board, and `GET /api/v2/task/{id}` confirmed all three moved. `draft` is the cheapest lane to seed: creating a task straight into `soon`/`prioritized` is refused with a 422 score gate (value, effort, urgency, intent_confidence).

# Traps hit this session

- **The board no longer opens on the lanes.** Since PR #339 (task 5412, merged to develop) `/board/<publicId>` renders the "Needs human attention" home view (`.hv-view`, "0 tasks on this board . 4 columns"), so `wait_for_selector('.lane')` times out on a fresh board whose tasks are not in a human-attention stage. Click the link "switch to full view" first (the earlier 4773/4966 recipes predate this). A throwaway "peek" script that screenshots and prints `body` text (not the whole class list - it is huge with Tailwind) finds this in one run.
- **Comment gate on the status PUT, scores still land.** `PUT {review_confidence, test_confidence, status: "testing"}` from `review` returned 422 `{"gate":"comment","missing":["comment"],...,"reason":"you need to add a comment explaining your move ... (a comment written by someone else does not count)"}` - but the two score fields in the same PUT WERE stored (re-GET showed 78 / 72). So the order is: PUT scores (or let the failed PUT store them), POST your own explanation comment, then repeat the status PUT; the second PUT succeeds with the scores echoed. Use `Invoke-WebRequest -SkipHttpErrorCheck` in PowerShell 7 to read the 422 body (`$_.Exception.Response.GetResponseStream()` does not exist on `HttpResponseMessage`).
- **A backgrounded `npm ci` dies with the Bash tool call.** `(npm ci ... &)` from the Bash tool is killed when the shell resets, leaving a half-written `node_modules`; the next `npm ci` then fails with `ENOTEMPTY: rmdir ...` and `rmdir /s /q` with "Access is denied". Fix that worked: `robocopy <empty dir> node_modules /MIR` then `Remove-Item node_modules -Recurse -Force`, then `npm ci` in the FOREGROUND (PowerShell, ~50 s, 614 packages). Also: calling `python C:\\projects\\...\\vault-api.py` from Bash without quotes loses the backslashes and prints nothing - run vault commands from PowerShell.

# Verdict recorded

APPROVED as a duplicate, task moved to `testing`; review_confidence 78, test_confidence 72 (scratch instance only). Open for the owner: is "stay in the editor with a message" the end state he wants (alternative: close but keep the lane open), and the unsaved-edit edge (follow-up 5521).

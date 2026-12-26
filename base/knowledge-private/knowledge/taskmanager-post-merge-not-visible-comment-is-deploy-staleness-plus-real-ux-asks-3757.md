---
title: taskmanager - a post-merge "I don't see the button" comment can be BOTH deploy staleness AND a real follow-up spec (task 3757 round 2)
source: JengoWork task 3757 (board 3), TODO re-dispatch 2026-09-20 after PR #140 merged
type: pattern
date_integrated: 2026-09-20
tags: [taskmanager, jengowork, deploy-drift, human-testing-failed-after-merge, sidebar]
relevance_to_jengo: same develop-vs-main deploy gap as task 1135, but this round showed how to prove it in two minutes and that the human's comment also contained genuinely new requirements - so neither "just deploy" nor "just re-implement" was the whole answer.
---

# Post-merge "I don't see it" = check the deploy line first, but read the rest of the comment

## What happened
PR #140 (admin-only "New folder" button in the AppSidebar Boards header) merged to `develop`, task went
to `testing`. the owner then commented: "I dont see the button ... I would expect the top to say Boards +
Board + Folder instead of just + Create board ... and at the bottom where it says new board it could also
say new folder". The task was re-queued as TODO (status back to `todo`).

## Two-minute proof it was not deployed (do this before reading the comment as a code bug)
1. `git merge-base --is-ancestor <merge-sha> origin/main` -> `NOT-DEPLOYED` (main = 21f50cc, 4 commits
   behind develop). Deploy line is `main`, see [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]].
2. `C:\buildagents\taskmanager\build-status.json` -> `deploy.commit` = `21f50cc6` (the same main commit).
3. Live bundle: `curl <internal-url>` -> find `assets/index-*.js` -> grep for a string
   only the PR introduced (`New folder name`, `Nieuwe map`): 0 hits, while strings from older shipped PRs
   (`Create board`, `New subfolder`) hit. That pinpoints "older build", not "wrong build".
The comment "I see just + Create board" was exactly the pre-#140 header, which matches.

## But the comment also carried real requirements
the owner's wording ("+ Board + Folder" in the header; a "New folder" beside the bottom "New board") was a
UX spec independent of the deploy gap. Shipping only a "please deploy" comment would have left those asks
undone; re-implementing without noticing the deploy gap would have looped a third time on "still don't see it".
Do both: ship the follow-up PR AND state the deploy gap plainly in the comment (one line: "needs a
develop-to-main release; this PR does not change that").

## Small implementation lessons
- Shortening a label to make a UI fit (#140: nl "Bord aanmaken" -> "Nieuw bord") is a compromise that the
  next design pass can undo: short visible labels ("Board"/"Folder") with the full name kept in
  `title` + `aria-label` fit the header and keep tooltips/test queries (`getByTitle`) stable.
- Bottom action row: `flex flex-wrap` + `flex-auto` buttons is enough - side by side when both fit,
  stacked when narrow, no width maths. Measured: en side-by-side at 16rem, nl stacked at 16rem.
- Verify with Vite dev + Playwright `page.route('**/api/**')` mock; kill only the dev server PID
  (`netstat -ano | grep :<port>`), never by image name.

## Reuse
On any taskmanager testing-failed / "I don't see it" comment after a merged PR: run the three deploy-line
checks first, then separately diff the comment's wording against the merged behaviour for new asks.

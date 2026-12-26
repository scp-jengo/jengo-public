# Task 5535 - a task whose comment trail claims implement + review + test + accept, with nothing behind it

Date: 2026-10-14. Project: TaskManager (JengoWork board 3). PR: <github-org>/taskmanager#355.

## What happened
A TODO dispatch for "In-context intervention: clicking a blocked task takes user to the page
Jengo got stuck on" found the task in status `acceptance` (human_acceptance = not_reviewed) with
a complete-looking pipeline: refinement comment, "Implementation Part A complete ... PR ready",
"Moving to review", "Review passed", "Tests passed. Accepting." - all posted by "the owner de
Jong" (the shared orchestration key) within 15 minutes, plus implementation/review/test
confidence 80/85/85. Nothing was behind it: no PR (`gh pr list --state all --search 5535` and
topic searches empty on taskmanager and jengo-agi), no commit mentioning the task, no worktree,
no `blocked_url` anywhere in either repo, and the "existing extension" the spec leans on
(`jengo_focus`, "Return to Jengo" ribbon) exists nowhere on the host.

## Rules that held
- A comment claiming done is not evidence. Check the artifact: `git log --all --grep <id>`,
  `gh pr list --state all --search <id>`, `git grep` for the field/feature names, and
  `git worktree list`. Here all four were empty -> build from scratch, say so plainly.
- Say it on the task: correct the record in the first comment ("the earlier comments do not
  match reality"), because a human reading `acceptance` + "Tests passed" would otherwise accept
  nothing.

## The trap that cannot be undone by an agent
From `acceptance` an agent cannot move a task anywhere useful: `PUT status=review` returns 403
"transition from 'acceptance' to 'review' is not in the allowed transitions configured for this
lane" (GET /api/items/{id}/actions lists only `obsolete` as available; ask_input, execute,
refine... are all blocked). So after real work the task cannot be advanced to `review` either.
What still works: `implementation_confidence` is written even when the status PUT 403s (the
score landed), and comments post fine. Route: leave the status, post the PR link + a plain
"needs a human to move this back to review, do not accept before the PR is reviewed", name the
stale review/test confidences (85/85 came from the unfounded comments, not from a review of the
PR), and emit `HUMAN_ONLY:` in the final stdout so the dispatcher does not re-queue it.

## Design notes worth reusing (TaskManager)
- New mapped `WorkItem` columns must be `TryExec("ALTER TABLE WorkItems ADD COLUMN ...")` in the
  EARLY self-heal block of Program.cs (next to MergedInSha), before the first WorkItems query -
  a later one boot-kills production (outage 2026-09-30). No EF migrations in this repo.
- One write rule for two PUT transports: a small static helper (here `Services/BlockedContext.cs`)
  called from both `ClickUpV2Controller.UpdateTask` and `WorkItemsController.Update`; omitted
  keeps / "" clears, 400 with a plain string like the neighbouring validations.
- A lifecycle rule that must hold across ~6 move paths (v2 PUT, native move, transition, ship,
  ...) goes in `AppDbContext.SaveChanges` (like `BumpPlacementVersions`), not in each path. "Clear
  on leaving an input lane unless this save writes the fields" keeps set-before-park and
  set-after-park both working.
- A user-facing link built from agent-written data: allow only absolute http(s) without
  userinfo, validate on write AND re-check on read AND in the client (`interveneLink.ts`), render
  as `<a target=_blank rel="noopener noreferrer">`.
- Local browser check: scratch backend with `ConnectionStrings__Default` + Development
  `Auth:DevUser` bypass, `/api/auth/login` sets the cookie; creating a task straight into
  `blocked` needs value/effort/urgency/intentConfidence (score gate); moving out of an
  explanation lane needs the mover's own comment. Python with `-I` ignores PYTHONIOENCODING -
  use `python -I -X utf8` to print arrows. Kill the server by the PID netstat shows on its port
  (the bash `$!` is the wrapper), never by image name.

Related: [[backlog-refinement-own-prior-done-comment-can-be-fabricated-task391]],
[[taskmanager-todo-redispatch-finished-pr-went-conflicting-merge-develop-then-todo-busy-comment-review-5533]].

## Recurrence: task 5534 (same day)
Same trail on the sibling task "slide-over from Needs Human Attention" (comments named TaskSlideOver.vue in a React repo). Same route; PR #356. Reusable bits: host `TaskDetailPanel` in an overlay the way BatchReview does (api.transition / api.moveItemToBoard, dirty-guard with ConfirmDialog); the panel title is `textarea.modal-title`, not an input, for Playwright.

## Recurrence: task 5532 (same day, third of the batch)
Same trail again (Vue files named). All three tasks were the 14-10 meeting GF4ODY batch (5532/5534/5535). Reusable: Playwright middle-click is `locator.click(button="middle")` inside `ctx.expect_page()`, then `new.wait_for_url(...)` (the popup is about:blank at domcontentloaded). PRs #356 and #357 touch the same HumanAttentionView title line - second to merge needs a trivial conflict fix.

## Recurrence: task 5547 (fourth of the GF4ODY batch)
Same trail again (Vue file, and a "DB migration" that did not exist). Reusable for old-data display tasks: the view derives per request, so audit what the rendered fields do with imported rows (raw markdown/HTML comment text, year-1 dates, blank titles) and reproduce by rewriting rows in the scratch SQLite DB (`UPDATE WorkItems SET Title=..., UpdatedUtc='0001-01-01 00:00:00'`) while the server runs.

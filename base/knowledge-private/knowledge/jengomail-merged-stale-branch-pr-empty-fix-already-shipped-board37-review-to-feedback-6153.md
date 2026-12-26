# JengoMail 6153: "Merged stale branch" PR #82 is empty, the fix shipped as PR #56; board 37 review lane only accepts feedback

Date: 2026-10-20. Board 37 (Jengo Mail), repo <github-org>/jengomail.

## What happened
- A stale-branch merge agent re-merged `fix/4354-more-menu-overflow` into develop as `fix/4354-more-menu-overflow-merged`, opened PR #82, created task 6153 and moved it to `review` itself within seconds (one comment, `implementation_confidence` 100). The TODO template then dispatched anyway, so the live status was `review`, not `todo`.
- PR #82: `changedFiles 0`, `origin/pr-82^{tree}` == `origin/develop^{tree}`. The fix (`.toolbar-more-menu { right: 0 }`) had already merged as PR #56 (`a367739`, 2026-09-30) and the original task 4354 was `done`. Same shape as 6058/6060/6064/6149 (re-merge twin of already-merged work).
- Verified on develop `4fa65e3`: single `.toolbar-more-menu` rule with `right: 0`; headless Chromium at 360px, menu x=132..352 (in viewport) vs x=313..533 with the old `left: 0` (control, proves the check discriminates).

## Handling
Did not merge or close PR #82 (closing is a human call per the 6064/6149 precedent). `gh pr comment` on the PR, ask comment on the task, assign the owner (id 3), status `feedback`. No score write.

## New fact
On board 37 the `review` lane has a configured transition list: `PUT status "needs input"` from `review` returns HTTP 200 with `{"err":"transition from 'review' to 'needs input' is not in the allowed transitions configured for this lane"}`. `feedback` IS allowed from `review` and is the park status there (board 3 uses `review input`). Read the body for `err` and try `feedback` next; no need to probe more.

## Cheap check for this class
`gh pr view N --json changedFiles` plus `git rev-parse origin/develop^{tree} origin/pr-N^{tree}` before any "merge stale branch" review. `git log --all --grep=<origin task id>` finds the original merge. A multi-ref `git fetch` fails whole if one ref is gone; fetch `refs/pull/N/head` on its own.

Related: review-dispatch-pr-body-claims-full-feature-net-diff-is-duplicate-of-merged-work-6058, jengomail-two-diverged-repos-pr2-merged-4184.

## Update 2026-10-20, task 6157 (PR #86, durable send outbox): net diff is not always 0 files
- Same agent, same minute as 6153/6154: PR #86 `feature/5190-durable-send-outbox-merged`, 16 conflicted files "resolved by taking both sides", task created straight into `todo` and flipped to `review` (implementation_confidence 90) about a minute later. The first status read said `todo`, the re-read before posting said `review`. Always re-read status immediately before the POST/PUT.
- `changedFiles` was 1, not 0: the only delta against develop was a blank line in `AGENT_PROGRESS.md`. A `changedFiles == 0` check would have waved this through as a real change. Check the content of the net diff (`git diff origin/develop origin/<head>`), not only the count.
- Proof the work already shipped: the merged PR's `headRefOid` (#69, cc93a94) equals the tip of the original feature branch, the squash (232c2e4) touches the same 35 files the branch changes against its merge-base, every file the branch added exists on develop, and the key symbols (OutboxQueue, SendNowAsync, SentCopy, OutboxWakeup, IsQueuedSend, CanSendNow) are present. PR #68 (the sent-copy work the notes say was "incorporated") merged the same day.
- Handling identical to 6153: `gh pr comment`, ask comment in the "What I need from you" format, assign the owner (id 3), `PUT status feedback` (accepted from `review`, no `err`). PR not merged or closed. The LOOP-BREAKER path (merge a healthy review-state PR) must NOT be used here: it would merge a whitespace-only PR.
- Open siblings still showing the same shape on the board: PR #83, #84, #85 (`*-merged` branches); check each for a net diff before trusting its "all conflicts resolved" notes.

## Update 2026-10-20, task 6155 (PR #84, sender-auth panel): third changedFiles-0 case, and one comment per event
- PR #84 `feat/task-4483-sender-auth-panel-merged`: changedFiles 0, `origin/develop^{tree}` == `origin/<head>^{tree}` (3c107b22). The panel shipped as PR #57 (+ #58, the 3-cell DMARC row fix) on 2026-09-30; the branch's three commits (0678299, cafb927, merge 9cae5f7) are pre-squash twins, so the stale tip is never an ancestor of develop.
- Dropped-work check beyond tree equality: take the stale branch's own added lines (`git diff -U0 <first-commit>^ <tip>`) and `git grep` each on develop. All present in evolved form (AuthResult DTO + cache field, SenderAuthPanel, 3-cell DMARC row), so "no functionality discarded" held.
- Dispatch timeline: task created in `todo` 18:27:22, resolver comment 18:27:39, resolver moved it to `review` 18:28:16 (implementation_confidence 90 already set). My first GET said `todo`, the re-read before posting said `review`. Nothing for the dispatch to repair on the score; do not overwrite the resolver's value without new evidence.
- Verification that fit a UI feature with no render test: `tsc` + `vite build`, vitest 59/59, backend `--filter "SenderAuth|InboundAuth|DkimAlignment"` 37/37, and Playwright against `vite --port N` with `page.route('**/api/**')`. Mock details that cost me three runs: MailView loads `/threads` (ThreadPage `{threads:[...]}`), not `/messages`; expand the account in the sidebar before the folder is clickable; the endpoint is `/senderauth` (no hyphen); the contact panel has its own toggle, so select `button.auth-toggle`; an unmocked object endpoint answered with `[]` throws `.map` of undefined (mock `/contact` as an object); `python -I` ignores PYTHONIOENCODING, use `-X utf8`.
- Dev server on this host: start it with PowerShell `Start-Process cmd /c "npx vite --port N --strictPort"` -PassThru to get a Windows PID, end it with `taskkill /F /T /PID <pid>` (kills the cmd -> npx -> node tree and nothing else). Remove the verification worktree afterwards (`git worktree remove --force`).
- Mistake not to repeat: I posted a verification comment first and the ask comment after, so one event produced two comments, and the first one said "left at review" before I moved the task to feedback. For this class post ONE comment: ask line first, evidence inside the details block, then assign the owner (id 3) and `PUT status feedback`. Everything else is as for 6153/6157: no merge, no close, `gh pr comment` on the PR.

---
title: JengoMail task 4576 — ConversationView already delegates to MessageView, task's own premise was false
source: JengoWork task 4576 (todo), <github-org>/jengomail, verified 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [jengomail, todo-dispatch, stale-task-premise, component-delegation, headless-playwright-harness]
relevance_to_jengo: a task description's stated root cause can be flatly wrong even with no prior comments and no competing PR — verify the claimed defect against the actual current code before implementing anything
---

# What happened

Task 4576 asked to "Extend sender-auth panel to ConversationView (threaded emails)", stating as
its premise: *"ConversationView renders its own layout and does not call MessageView, so threaded
messages show no auth panel."*

Reading `frontend/src/ConversationView.tsx` on `origin/develop` showed the opposite: every
expanded thread message is rendered by literally calling `<MessageView message={detail}
accountId={accountId} folder={folder} .../>` (unchanged since task 1456, 2026-09-17). Today's PR
#57 (task 4483, merged 2026-09-30, see
[[jengomail-sender-auth-panel-4483-pr57-partial-implementation]]) added `SenderAuthPanel`
unconditionally inside `MessageView` — so `ConversationView` started rendering it automatically,
as a pure side effect of the delegation, with zero additional wiring. `d454a47` (ConversationView's
creation) is a confirmed git ancestor of `5d6a2c0` (PR #57's merge commit).

# Principle

When a component-composition task's premise is "component B doesn't call component A", don't take
that as given — grep the actual import/render call. A delegating child automatically inherits any
later feature the parent gains, with no PR needed for the child at all. A task like this can be
filed correctly at spec time and become stale-and-wrong purely because an unrelated task (here,
4483) landed in the interim and closed the gap as a byproduct. Zero prior comments and zero
competing PR do not mean "definitely untouched, safe to implement" — they can also mean "already
resolved by someone else's unrelated merge, nobody ever linked the two tasks."

This is a variant of the existing "CROSS-TASK SYMPTOM CHECK" (todo-dispatch prompt item 5) but one
step earlier in the causal chain: that check looks for a sibling task's fix landing on the same
lines the bug report cites; here the fix landed on a DIFFERENT file (`MessageView.tsx`) the task
never mentioned, and only reached the reported location (`ConversationView.tsx`) via an existing
architectural delegation nobody had to intend for this specific task.

# Verification

Live Playwright check (no permanent worktree changes — a throwaway `dev-conversation-harness.tsx`
+ `harness.html` mounting the real, unmodified `ConversationView` with two mocked thread messages,
deleted before ending the session): both messages rendered their own `.auth-panel` with correct
pass/fail badges (`auth-panel count: 2`), and clicking to expand one triggered the real
`/api/accounts/{id}/senderauth` on-demand fetch (via `page.route()` mock) and rendered the full
From/Reply-To/DMARC/DKIM/SPF table with mismatch warnings — identical behavior to the single-message
view. This mirrors the harness technique in
[[jengomail-sender-auth-panel-4483-pr57-partial-implementation]]'s own verification note, reused
here for the conversation-view composition instead of the single view.

# Implications for Jengo

- No PR was opened for this task — a code-diff-shaped ClickUp/JengoWork task can have a correct,
  fully-shipped answer of "zero lines needed" when its premise is checked against current code
  instead of assumed. Routed via the merged-PR "if nothing remains" table (reconcile to `testing`
  with a one-line explanation), even though no PR of THIS task's own was merged — the deliverable
  already existed on `develop`.
- The `implementation_confidence` score-gate rejected a direct jump to `testing` (422,
  `review_confidence` missing) even for a no-code-change conclusion — fell back to `review` per the
  SCORE-GATE 422 HANDLING protocol, since `review_confidence` belongs to a later dispatch stage,
  not the TODO stage.

# Connections

- [[jengomail-sender-auth-panel-4483-pr57-partial-implementation]] — the PR whose merge today
  silently closed this task's entire scope as a side effect

# Review round (same day, REVIEW dispatch, no PR to review)

The todo session's comment said "moving to testing" but the status PUT was 422'd by the score gate and
fell back to `review` — so the task sat at `review` with a stale "moving to testing" claim and no PR.
The review session treated that claim as something to falsify, not inherit, and re-derived it:

- Static trace on `origin/develop` (5d6a2c0): `MailView` passes `accountId`/`folder` -> `ConversationView`
  -> `MessageView` -> `SenderAuthPanel` (which returns `null` if any of accountId/folder/uid is missing,
  so the prop flow is load-bearing, not cosmetic). Thread details come from the same `api.message()`
  call as single messages, so `uid` and `authResult` are present.
- Live check with a DIFFERENT harness than the todo session: throwaway `harness4576.html/.tsx` at the
  frontend root of a detached `origin/develop` worktree, served by `vite` on an isolated port (own PID
  killed afterwards), driven by Python Playwright with `page.route()` mocking `/senderauth`.
  Result: 2 expanded messages -> 2 panels, 1 collapsed row -> 0 panels, 0 fetches before any click, one
  fetch (right uid) after clicking one panel, DMARC-fail + Reply-To-mismatch warnings rendered, zero
  console errors. Moved to `testing` with review_confidence 88 / test_confidence 80.
- Comment gate ordering (already documented for other tasks): a status PUT that also carried the score
  fields was rejected wholesale with `422 {"gate":"comment","missing":["comment"]}` - the scores did NOT
  land either. Post the comment first, then send status+scores in one PUT; it succeeded on the retry.
- Side observation, not in scope: `origin/develop`'s `frontend/package.json` lists `lucide-react` but
  `package-lock.json` does not, so `npm ci` fails there (`npm install` works). No CI or deploy path uses
  `npm ci` today (README says `npm install`), so it is latent, not breaking.

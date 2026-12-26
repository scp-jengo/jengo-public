# A scripted-model test suite cannot find defects in the model's judgement: a real-model probe found two in Meet's meeting feed (task 4969)

**Date:** 2026-10-17 - JengoWork board 3, task 4969, jengo-live-meeting PR #114 (commit cbdc871).

## What happened
- PR #114 (meeting decisions into Knowledge, Work and per-person briefings) was finished with 63 feature tests, but every one of them scripts the model's answer. Its `implementation_confidence` was 72, listing "nothing has run on a real model" as the main doubt.
- The confidence monitor (task 5275) sent the task `review -> todo` for rework (72 < 80). Re-sending the same PR would have been a no-op, so this dispatch did the one thing the doubt named: ran the real analysis prompt against the real model (`gpt-4o-mini`, the server's own call shape, `OPENAI_API_KEY` already in the session environment) on three sample transcripts, calling `feed.buildAnalysisMessages` / `parseAnalysis` / `reviewCandidate` / `resolveProject` directly, with no Work, Knowledge or routing call.
- Two real defects showed up on the first run:
  1. A transcript that named no project at all still got a board at 80-85% confidence ("the new landing page ... a client project"). `resolveProject` assigned the meeting, so items would have been filed and sent to the wrong people. Tightening the prompt did not stop the model (it still returned the board at 85%).
  2. A customer price promise ("the extra module costs 4500 euro", "I will send them that quote") came back `consequential: false` at 85%, i.e. it would not have waited for approval in Automatic mode.
- Both rules are now enforced in code: the model's board counts only when the title / host context / a spoken line names it (`boardIsNamed`, bracket part of the board name and the squashed form count); money, price, contract and credential words in an item or its transcript line force `consequential` (`looksConsequential`). Each has a unit test, a server-level test and a browser check, mutation-checked.

## What worked
1. Probe in a throwaway script outside the repo, requiring the worktree's own modules: three transcripts (clear / names no project / Dutch), print what the review step would decide per item (verified quote, holds, project). Takes minutes and costs a few cents.
2. A second probe: the real flow with the real model in Automatic mode against in-memory Work / routing / Knowledge stand-ins, run three times. Runs 2 and 3 made no Work/routing/Knowledge call at all - the idempotency rule holds with the real model, not only with a scripted one.
3. Ground "my reading" numbers in the other system's source: the 70 threshold was `WhoNeedsToKnowRouter.ConfidenceThreshold = 70` on TaskManager `origin/develop` (`git grep` there; the local clone did not have it).

## Traps met
- Adding a guard that scans neighbouring transcript lines (the two lines before the quote) for money words over-flagged: a harmless commitment right after a price line became consequential and broke the existing tests. Scan only the item's own text and the line it was said on.
- A compact-form match ("taskmanager" for "Task Manager") must apply only to multi-word names, otherwise "paymentsgateway" matches a board called "Payments".
- Model output is not steady between runs: the 4500 euro statement was its own item in one run and absent in another. A code guard only sees extracted items, so say so as a remaining uncertainty instead of claiming coverage.
- The agent's GitHub tokens (<ci-account> keyring, git credential helper, vault) all return 403 on check runs; a PR's CI result is unreadable to the agent. Do not borrow another account's token from the vault to get around it.

## Routing after the rework
Score went 72 -> 78 (real model exercised, threshold confirmed, two defects fixed; CI unread, no real-board run, "handle all related tasks" reading unconfirmed). Still below 80, so a move to `review` would be bounced by the same monitor and re-dispatch the task in a loop. Posted ONE needs-input comment (`**What I need from you:** ...CI is green and approve advancing at confidence 78`) and moved the task to `needs input`: the remaining gaps are all human-only.

## Reuse
Any feature whose rules lean on a model's judgement (project pick, "is this consequential", "is this a decision"): before scoring, run the real prompt on 3 short transcripts and read the decisions. If the model ignores an instruction in the prompt, the rule must live in code. See also `vision-prompt-real-model-probe-with-wikipedia-photos-before-merge-5172.md` (same lesson for a vision prompt) and `taskmanager-approved-hold-returns-task-to-todo-hop-todo-busy-review-lands-4969.md` (the dispatch before this one).

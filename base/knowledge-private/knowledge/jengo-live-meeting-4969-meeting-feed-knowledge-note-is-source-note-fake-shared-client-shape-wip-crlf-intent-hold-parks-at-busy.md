---
title: Meeting feed (4969): the Knowledge client read the wrong field and its fake had the same mistake; adopted WIP was CRLF noise; an intent hold parks a finished task at busy
source: JengoWork task 4969, <github-org>/jengo-live-meeting PR #114
type: pattern
date_integrated: 2026-10-15
tags: [jengo-live-meeting, meeting-feed, contract-test, stand-in, crlf, adopted-wip, intent-hold, lane-transitions, jengoknowledge, routing-4968]
relevance_to_jengo: three traps that cost nothing to avoid once named - and one that would have silently written duplicate Knowledge facts in production
---

# What 4969 taught that the code does not show

The feature itself (after a meeting: project or "unknown - please assign", items with a transcript-verified time and
quote, holds, Work/Knowledge proposals, per-person briefings through Work's routing step, idempotent re-runs) is in
`docs/meeting-feed.md` in the repo. These are the parts that are not.

## 1. A fake written next to a client shares the client's wrong assumption

`createKnowledgeClient().findFact` looked for the idempotency marker in `fact.note`. JengoKnowledge renders a fact as
`{ id, statement, ..., source: { fileId, note } }` (`KnowledgeToolService.RenderFactsAsync`), so the marker is at
`source.note`. The in-memory stand-in (unit tests) and the HTTP stand-in (server test) both returned `note` at the top
level, because the same hand wrote client and fake. Everything was green. Effect in production: a Knowledge write that
timed out but landed would never be found again, and the retry would assert the fact a second time (a fact has no
duplicate guard of its own).

Found only by reading the real server's source before documenting the client. Fix: read `source.note` (still accepting
the flat shapes), widen the lookup (`q` = first 240 chars of the statement, `limit=200`), and add
`test/feed-clients.test.js`, which holds all three clients (Work ClickUp-v2, responsibilities + routing, Knowledge) to
answers copied from the controllers/renderers, including both JSON casings and the 409 `existingId` shape. Putting the
old lookup back fails that test; it passed every other test.

Rule: for any client of another service in this stack, one test whose canned responses come from the SERVER's source
(DTO record, renderer, controller `return`), never from what the client wishes it got. The routing client also needed
the other direction: `RoutingController.Submit` validates source <= 40, sourceLink http(s)/site path <= 500,
workstream <= 100, idempotencyKey <= 200 without control chars, scopeId int - the test runs every event the feed
builds through those same checks.

## 2. A stalled session's worktree can show a 14,000-line diff for 700 real lines

The previous session wrote its files with CRLF on Windows; the repo is LF. `git diff --stat` said 7,332 insertions /
6,639 deletions (index.html alone 9,581 lines). `git diff --stat --ignore-space-at-eol` said 708 / 15. In Git Bash,
`git show HEAD:f | grep -c $'\r'` is NOT a usable check here (it reported every line as CR for blobs that are LF);
`od -c` on the first lines or a Python byte count is. Fix: `python` read bytes, replace `\r\n`, write bytes; then
`git diff --stat` is the real size. Always do that BEFORE reading the diff, or the WIP looks like a rewrite. Related:
`jengo-system-private-worktree-crlf-vs-lf-blob-git-status-clean-until-first-edit-4812.md`.

Also: editing with Python `open(p).read()/write()` in text mode would have done the same to a file again; use
`newline=''` or bytes (the Edit tool preserves endings).

## 3. todo -> review is not an allowed hop on board 3, and an intent hold stops agents at busy

- `PUT status=review` from `todo`: 403 "transition from 'todo' to 'review' is not in the allowed transitions". `todo` ->
  `busy` is allowed (200), then `busy` -> `review`.
- The refinement had left `intent_confidence` 60 < 80; the task was dispatched anyway. At `busy` -> `review` the server
  answers 403 "held for human approval (intent_confidence 60 < threshold 80) ... agents cannot advance it until a human
  approves" (task 5265; `advance_hold_stage: prioritize`). Task fields `advance_hold_stage` / `advance_hold_reason`
  show it.
- What still works: `PUT {implementation_confidence}` on its own (200, echoed), comments, and `needs input`. Route:
  comment with `**What I need from you:** ...` first, then `needs input`; PR stays ready, evidence stays in the PR body.
  Emit `HUMAN_ONLY:` on stdout.
- Do not try todo -> review first and read the 403 as the whole story: the hop and the hold are two separate gates.

See also task 5531 (early intent hold: the hold fires late, after the sweep already dispatched at `todo`; the dispatch
of a held task is the symptom, not something to work around).

## Design facts worth knowing before touching the feed

- One threshold for "not sure enough to act": 70, the same number Work's routing step holds events under. A person's
  approval clears the item's own holds, never a missing project, and the routing event still goes out `consequential`,
  so Work holds it for its own approver.
- Source time is the transcript line that holds the quote, never the model's `time`; an unlocatable quote is shown but
  `unverified_source` holds it for good.
- `analysedAt` is stamped AFTER the proposals exist, so a reader (the Briefings tab poll) never sees "analysed" with
  empty proposals.
- A same-title task on the board (Work's 409 `existingId`) is the task, and gets the source comment once (marker).
- Skipped steps carry a CODE with EN + NL sentences; free text as a skip reason reaches the page as a raw i18n key.
- Windows host: `UV_HANDLE_CLOSING` libuv assertion aborts test files that start the server at exit (iam-only,
  past-meetings-tenant-isolation, api-no-store flaking); the same file fails the same way on clean develop. Compare with
  a clean develop worktree (junction `node_modules`; remove the junction with `rmdir` BEFORE `git worktree remove`).

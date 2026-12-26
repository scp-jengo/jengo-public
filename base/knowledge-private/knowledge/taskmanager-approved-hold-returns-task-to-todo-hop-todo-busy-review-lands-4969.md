# Approved intent hold: the task comes back as TODO, and todo -> busy -> review lands (task 4969)

**Date:** 2026-10-17 - JengoWork board 3, task 4969 (jengo-live-meeting PR #114).

## What happened
- 2026-10-14: PR #114 was finished, `implementation_confidence` set, but `busy -> review` was refused (403, task 5265 intent-confidence hold, 60 < 80). The task was parked.
- 2026-10-15: the owner approved the hold in a comment ("advance hold approved ... the task may continue"). Nothing moved the task. Later comments: "agreed on intent", then an automatic `[QUOTATION]` pass reused an old quote.
- 2026-10-17 18:50: "Automatic fire retry (task 5524)" moved `planned -> todo` and dispatched a TODO session. The PR had been finished three days earlier and was untouched.

## What worked
1. Recognise the dispatch as a hand-off, not new work: PR open, mergeable, 0 behind develop, worktree clean, hold approved in the comment thread. Do not rebuild.
2. Re-verify independently in the existing worktree (feature tests, full unit suite, the feature's Playwright spec) and compare the red tests with the PR body's known-red list.
3. `PUT todo -> review` is refused on board 3 ("transition from 'todo' to 'review' is not in the allowed transitions configured for this lane", HTTP 403). That PUT still stored `implementation_confidence`. Hop `todo -> busy`, post the comment, then `busy -> review` with the score: it lands now that the hold is approved.

## Why it matters
- The approved hold does not move the task by itself; the next dispatch (a retry or a sweep) is what carries it, and it arrives as a TODO session. A TODO session that treats it as a fresh implementation burns hours; one that treats it as "verify and hop" finishes in minutes.
- A 403 with an `err` body on a status PUT is a lane rule, not a permission problem: read the body, try the neighbouring hop.

## Reuse
Before touching code on a re-dispatched task with a finished PR: (a) read comments for a human hold approval, (b) PR state, (c) re-run its checks, (d) hop `todo -> busy -> review`, one comment, score in the same PUT.

Related: the earlier park of the same task (memory note `jengo-live-meeting-4969-meeting-feed-pr114-ready-needs-input-intent-hold`) and `jengo-live-meeting-4969-meeting-feed-knowledge-note-is-source-note-fake-shared-client-shape-wip-crlf-intent-hold-parks-at-busy`.

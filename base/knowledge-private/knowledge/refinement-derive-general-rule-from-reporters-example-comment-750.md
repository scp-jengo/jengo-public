---
title: Refinement — derive a general rule from a reporter's example-based clarifying comment, don't route to needs-input
date: 2026-08-28
task: JengoWork 750 (taskmanager board, jengo-agi cluster)
---

## Pattern

A backlog ticket's own description said "enforce a comment on every task status change." Before
refinement, the owner had already left a clarifying comment narrowing that scope — but only via a
list of concrete examples, not a stated general principle:

> "when moving from refined to someday planned or todo we dont need a comment... but from needs
> input, feedback or from review back to any other lane it does need a comment... from testing to
> acceptance or to done, from acceptance as well, does not need a comment."

This is a distinct shape from the two existing needs-input triggers already in the refinement
skill:
- It is NOT [[todo-task-own-dod-requires-pre-implementation-human-goahead]] — there's no open
  production-config decision left for the owner to make; he already decided.
- It is NOT [[refinement-diagnostic-fork-needs-reporter-facts-not-the owner-decision]] — there's no
  missing fact only the reporter has; the owner IS the reporter and already supplied everything he
  has to give.

What's actually missing is a *generalization step*: the examples don't literally cover every
lane (e.g. `blocked` was never mentioned), and writing the Done-when as a literal transcription of
the examples would leave exactly the kind of loophole the ticket exists to close (the original bug
— task 476 moved silently to `needs input` — isn't a "FROM X" case at all, so a naive reading of
"from needs input... back to any other lane" doesn't even cover it).

## Resolution

Find the simplest rule consistent with every example given, apply it symmetrically where the
examples are silent, and say so explicitly in the spec rather than guessing silently or stalling
on needs-input:

- Derived rule: a transition is comment-required iff either its before- or after-status is one of
  the "explanation lanes" (`needs input`/`feedback`/`review` — the ones the owner named). This
  reproduces every example he gave AND closes the original arrives-at-needs-input gap by symmetry
  (arriving is the mirror of leaving).
- Extended `blocked` into the same set by analogy (same "I hit an obstacle, human needs context"
  category as `needs input`) since the owner didn't mention it — but flagged this specific extension,
  by name, in the task's own Technical Notes ("the owner's comment #2923 didn't name it explicitly;
  confirm during review") instead of either silently including it or routing the whole task to
  needs-input over one inferred edge case.
- Moved the task to `refined`, not `needs input` — the core rule is fully specified and buildable;
  only one edge extension needs a cheap review-time confirmation, which is what PR review is for.

## Reuse

When a task's own comment thread contains a business rule stated only as examples: don't
transcribe the examples verbatim into Done-when (undergeneralizes, leaves gaps) and don't route to
needs-input just because the examples don't enumerate every case (overcautious — the owner already
did the judgment-call part). Derive the smallest general principle that reproduces every example,
apply it to the silent cases, and name any inference that goes beyond the literal examples inline
in Technical Notes so a reviewer can correct it cheaply instead of burning a whole needs-input
round trip.

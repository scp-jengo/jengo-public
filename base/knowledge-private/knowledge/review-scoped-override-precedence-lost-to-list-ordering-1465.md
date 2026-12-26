---
title: Scoped-override precedence silently lost to list ordering + first-match lookup (JengoMail task 1465, PR #12)
source: JengoWork task 1465 (JengoMail, board 37), REVIEW dispatch, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [code-review, scoping, precedence, ordering, first-match-lookup, jengomail, correctness-bug]
relevance_to_jengo: recurring review-check gap — the giant per-project REVIEW-dispatch prompt
  already catalogues ~70 named "CHECK" patterns for correctness bugs a diff-only read misses,
  but none of them cover this specific shape (a narrower-scope override losing to a
  broader-scope default purely through list ordering + first-match lookup, not through any
  validation bug). Worth a named entry the same way the other confirmed instances are.
---

# Scoped-override precedence lost to list ordering + first-match lookup

## Core Claims

1. Task 1465 (JengoMail snippets/templates) explicitly required "per account of globaal"
   scoping — a snippet's shortcut is allowed to repeat across scopes on purpose, validated by
   `SnippetsController.ValidateAsync`'s clash check being scoped to `AccountId` (a global
   ";groet" and an account-1-only ";groet" can coexist by design).
2. The two real UI consumers of that data (`ChatDock.tsx`, `views/ChatView.tsx`) fetch the
   combined list with `api.snippets()` (no `accountId` argument) and resolve a typed
   `;afkorting` via `findSnippetByShortcut`, which is a bare `.find()` — first array match
   wins, with no scope-awareness at the lookup site at all.
3. `SnippetsController.List`'s query is `OrderBy(s => s.AccountId == null ? 0 : 1)
   .ThenBy(s => s.Name)` — global rows ALWAYS sort before account-scoped rows, for every
   list call, including one explicitly filtered by `accountId`.
4. Combined, these two facts mean the intentionally-supported "account-specific override"
   case can never actually win: whenever a global snippet and an account-scoped snippet
   share a shortcut, the global one is always returned first and always wins the `.find()`,
   even when the caller correctly threads the current account context through. The
   account-specific content silently never gets used, with zero error, zero warning — for a
   multi-account mail client, this means the WRONG signature/text could go into a real email.
5. Live-reproduced (not just read statically): created a global `;groet` and an
   account-1-scoped `;groet` via curl against a real running instance seeded with a scratch
   SQLite DB, then confirmed `GET /api/snippets?accountId=1` still returns the global row
   first in the JSON array — proving the bug survives even a *correctly* account-scoped
   fetch, not just the two call sites' actual bare `api.snippets()` omission.

## Key Relations

- This is a **narrower, more mechanical sibling** of `PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC`
  and `DOD-ASSERTS-PRE-EXISTING-PROTECTION` (both already catalogued in the JengoWork
  REVIEW-dispatch prompt): those catch a stated requirement whose supporting mechanism turns
  out incomplete/absent; this one catches a requirement whose supporting mechanism (scoped
  uniqueness validation) is genuinely present and correct on the WRITE side, but defeated on
  the READ side by an unrelated, easy-to-miss ordering choice.
- Same underlying shape as CSS specificity bugs and config-override-precedence bugs generally:
  "the more specific rule should win" is a property of the RESOLUTION step, not of the DATA
  model — a correct data model (nullable `AccountId` scoping, correctly validated) says
  nothing about whether the code that later resolves a key against that data actually prefers
  the narrower scope.
- Directly connects to `[[jengomail-snippets-composer-not-built-wire-into-existing-surface-1465]]`
  (same task, prior TODO-dispatch session's own knowledge doc) — that doc reasoned correctly
  about WHERE to wire the insertion mechanism (the closest real "compose" surface, given the
  sibling composer/palette tasks aren't built yet) but didn't anticipate that the SAME
  decoupled `snippets.ts` module it praised for reusability also centralizes this precedence
  bug into one function (`findSnippetByShortcut`), making the fix a single, well-isolated
  change once flagged.

## Architecture / Mechanism

`frontend/src/snippets.ts:17` `findSnippetByShortcut(snippets, shortcut)` does
`snippets.find(s => s.shortcut.toLowerCase() === normalized)` — order-dependent by
construction. `JengoMail.Api/Controllers/SnippetsController.cs:35`'s `List` endpoint is the
sole source of that array's order, and it hardcodes global-first regardless of the caller's
own `accountId` filter. Neither file is wrong in isolation; the bug only exists in their
composition, which is exactly why a diff-only read of either file passes a casual review — the
`ValidateAsync` scoping logic (the part a reviewer is drawn to check, since it's the ticket's
headline feature) is completely correct, and `findSnippetByShortcut` reads as an ordinary,
unremarkable `.find()` until you ask "which snippet SHOULD win when two match, and does
anything enforce that."

## Implications for Jengo

Add this as a review habit for ANY feature with a documented "narrower scope may override a
broader default for the same key" model (per-account vs global, per-tenant vs platform
default, per-user vs org preference, feature-flag environment overrides): after confirming the
WRITE-side uniqueness/validation is correctly scoped, separately ask "when both scopes define
the same key, which one does the actual RESOLUTION path return, and is that intentional?" —
then verify live with the cheapest possible repro (create both, fetch the combined/filtered
list exactly as the real consumer does, read the array order) rather than trusting that correct
validation implies correct resolution. This is cheap to check (one existing worktree, one
scratch DB, ~10 curl calls) and easy to miss because the two halves (query ordering, lookup
function) usually live in different files/layers and neither one individually looks buggy.

## Connections to Existing Knowledge

- `[[jengomail-snippets-composer-not-built-wire-into-existing-surface-1465]]` — same task,
  implementation-session knowledge doc; this finding is the review-session follow-up on the
  exact reusable module that doc highlighted.
- `[[jengomail-dev-auth-bypass-sqlite-seed-verify]]` — same dev-auth-bypass + scratch-SQLite
  verification technique reused here (launch on a free port + isolated `Data:Dir`, seed rows
  directly via `sqlite3`, curl through the real controller) to get a live, falsifiable repro
  instead of a static-reading guess.
- The JengoWork REVIEW-dispatch prompt's own ~70-entry "CHECK" catalogue (jengo-agi
  `AgentCoordinator.BuildReviewTaskPrompt`) — this pattern is a candidate for addition there,
  worded generically (not JengoMail-specific), since the shape (scope-precedence lost to
  list-ordering + first-match lookup) is plausible on any repo with a similar override model.

## Actionable Takeaways

- When reviewing a "per-X or global" (or any narrower/broader scope pair) feature: check the
  RESOLUTION/lookup code path separately from the WRITE/validation code path — correct
  uniqueness scoping on write does not imply correct precedence on read.
- Prefer fixing this class of bug by making the narrower scope win explicitly in the lookup
  function (sort/filter by "has the specific scope" before falling back to global) rather than
  only reordering the backend query — the frontend lookup should not depend on the backend
  returning rows in a specific, undocumented order to be correct.
- Live-reproduce with the cheapest available seed technique before writing the finding into a
  review comment — a static "this looks like it could be backwards" claim is weaker and slower
  to act on than a demonstrated curl repro with the actual wrong JSON order attached.

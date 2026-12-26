---
title: Native <select> silently defaults to the first list entry when a nullable field is unset
source: task 866 / PR #11 (<github-org>/jengo-live-meeting), review session, 2026-08-29
type: pattern
date_integrated: 2026-08-29
tags: [code-review, frontend, html-select, default-value, ui-bug, fallback-logic]
relevance_to_jengo: added as a new numbered CHECK branch (sixty-fourth) in AgentCoordinator.cs's
  BuildReviewTaskPrompt, so future review sessions catch this class of bug before merge instead
  of after a host silently misfiles real data.
---

# Native `<select>` defaults to the first option when a nullable classification field is unset

## Core Claims

1. A plain HTML `<select>` with no explicitly-selected `<option>` always defaults to the FIRST
   option in DOM order — this is spec behavior, not a bug in any specific browser.
2. Render code that only sets `select.value` inside an `if (someNullableField) { ... }` branch
   leaves the ELSE case unhandled by omission — the select does not stay "unset", it silently
   picks whatever the underlying list's natural order put first.
3. If that list's natural order is controlled by an unrelated concern (alphabetical sort, id
   order, creation order) rather than the feature's intended fallback value, the UI silently
   pre-selects an effectively arbitrary — and often wrong — value with zero visual signal.
4. This defeats an otherwise-correct SERVER-side fallback: the server's own "default when no
   value was sent" logic only fires when the client sends nothing, but a `<select>` always has
   *some* value once rendered, so the client always sends one.
5. The bug is most dangerous for PRE-EXISTING records created before the new nullable field was
   introduced — they never get a value for it and are the most likely, most immediate trigger.

## Key Concepts

- **Nullable classification field**: a field whose absence is a real, expected, first-class
  state (not yet classified, legacy record, classification failed) rather than an edge case.
- **Native default-first-option behavior**: per the HTML Living Standard, a single `<select>`
  without a `multiple` attribute and with no option marked `selected` behaves as if its first
  option were selected — `select.value` reads that option's value with zero JS ever having
  touched it.
- **Silent misfiling**: the failure mode isn't a crash or a validation error — it's the correct
  UI shape (a select, with a real selected value) doing the wrong thing.

## Architecture / Mechanism

```js
function renderBoardSelect(boards, targetBoard) {
  const select = document.createElement('select');
  (boards || []).forEach(b => { /* append <option> for each */ });
  if (targetBoard && !targetBoard.isNew && targetBoard.boardId) {
    select.value = targetBoard.boardId;   // only path that ever sets a value
  }
  // else: nothing sets select.value — browser defaults to boards[0]
  return select;
}
```

When `targetBoard` is `null` (this PR's own explicit "classification never ran" state, tested
directly in its own unit tests as a valid case), nothing sets `select.value`. The browser's
default-first-option behavior takes over silently. Confirmed live for this exact case: JengoWork's
`GET /api/boards` returns boards alphabetically — "a client Insights" (id 2) sorts before "Meeting
Agent" (id 6), the documented intended fallback — so an unclassified item's dropdown pre-selects
the wrong board.

## Implications for Jengo

- A code review that only checks "does the happy-path branch set the right value" misses this —
  the bug lives entirely in what's absent from the else branch, easy to skip when skimming a diff.
- A PR's own unit/e2e tests can pass 55/55 + 4/4 while never catching this, because the tests
  assert the select is *present*, not what its *default value* is when nothing was explicitly set.
- A claimed "verified the board-6 fallback path end-to-end" note in an AGENT_PROGRESS entry can be
  true for a server-side/API-level check (calling accept with no boardId in the body) while being
  silently false for the real UI a host actually clicks through — these are different code paths.
- Any feature with a nullable/optional field feeding a dropdown's pre-selection, where the
  fallback value must be a SPECIFIC one (not just "some" value), needs the fallback surfaced
  explicitly in the client, not left to implicit browser defaults.

## Connections to Existing Knowledge

- Sibling to the FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS check (a JSON-parse `?? true`-shaped
  default silently re-granting behavior to legacy records) — same root shape (a nullable field's
  absence resolving to an unintended default), different mechanism (browser DOM default vs. JS
  `??` operator).
- See also DUAL-SYSTEM-SETTINGS-TOGGLE-ORPHANED and MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED for
  the broader family of "the code path looks complete but a specific state is never actually
  reached/handled" review findings.

## Actionable Takeaways

- Added as a new numbered CHECK ("NATIVE-SELECT-DEFAULTS-TO-FIRST-OPTION..." — sixty-fourth
  branch) to `AgentCoordinator.cs`'s `BuildReviewTaskPrompt`, so future review sessions check the
  ELSE branch of any conditional `<select>` pre-selection, not just the happy path.
- Fix direction for this class of bug: have the server expose which entry is the intended
  default in the SAME response the client uses to populate the list (e.g.
  `{ boards, defaultBoardId }`), and have the render function explicitly fall back to it —
  never leave a specific-default requirement to implicit browser behavior.

## Resolution (2026-08-29, same day, PR #11 merged)

Fixed exactly per the recommended fix direction: `GET /api/jengowork-boards` now also returns
`defaultBoardId` (the server's `JENGOWORK_LIST_ID`), and `renderBoardSelect()` explicitly sets
`select.value = defaultBoardId` whenever there is no real classification, instead of relying on
browser default-first-option behavior. While tracing the fix, the implementer also found and
fixed an adjacent bug in the same render path: the per-meeting section's item cards never
received the meeting's own `targetBoard` at all (only the flat combined table did), so even a
*correctly classified* meeting filed to board 6 from that section — a second instance of "the
happy-path branch never receives the value it needs," caught only because fixing the first bug
required re-reading every caller of `renderBoardSelect`/`renderProposalCard`.

Independently re-verified in the follow-up review session (not just re-reading the diff): checked
out the PR branch, ran the full suite fresh (55/55 unit + 6/6 Playwright e2e, including 2 new
regression specs added by the fix — one asserting the `defaultBoardId` API contract, one stubbing
a board list where the wrong board sorts first and asserting the select value in both the
per-meeting section AND the combined table). Confirmed the fix resolves the exact reproduction
this doc's "Architecture / Mechanism" section describes. Merged via `gh pr merge --squash
--delete-branch`.

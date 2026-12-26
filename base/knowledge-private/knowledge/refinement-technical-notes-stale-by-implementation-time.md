---
title: A refinement session's own technical notes can go stale between refinement-time and implementation-time
source: a client Insights task 869eg3pqn, PR #884
type: pattern
date_integrated: 2026-08-10
tags: [refinement, clickup-workflow, cross-task-symptom-check, code-review, stale-analysis]
relevance_to_jengo: generalizes a gap the existing CROSS-TASK SYMPTOM CHECK (BuildTodoTaskPrompt
  step 5) doesn't fully cover — it assumes staleness comes from a SIBLING task shipping a fix;
  this is the SAME task's own refinement analysis going stale because an unrelated PR round
  landed after refinement wrote its Technical notes but before an implementer picked it up.
---

# A refinement session's own technical notes can go stale between refinement-time and implementation-time

## Core Claim

A ClickUp task's refined description (written by `/clickup-refinement`) can cite a specific,
detailed root cause with file:line precision — and still be factually wrong by the time an
implementing session picks the task up, if the cited code changed in between. This is distinct
from the existing "sibling task already fixed it" pattern: here it's the SAME symptom, on the
SAME task, and the staleness is the refinement session's OWN technical analysis becoming outdated,
not a different ClickUp ticket's fix landing in parallel.

## Concrete Case

Task 869eg3pqn's refined description (written 2026-08-10T09:19) stated as an open gap: "the raw
`Description@NL` tag leaks into `ChangeDetailsModal.jsx`'s own `ProposedData`/`OriginalData` diff
— the PR #843 `FormatFieldLabel` choke-point fix never reached it." This was accompanied by a
detailed knowledge doc (`a client-translation-change-invisible-in-pending-approval-queue.md`) and
an AgentCoordinator.cs review-prompt CAVEAT, both citing this as a still-open, independently
confirmed finding.

Before implementing, running `git log -p -S "FormatTaggedJsonKeysForDisplay"` against current
`develop` showed a SEPARATE follow-up commit to the SAME PR #843 (`da15caa8`, same day as the
original PR, same underlying task 869eed1d8) had already added exactly the missing wiring —
`TranslationService.FormatTaggedJsonKeysForDisplay` called directly inside
`ChangesController.GetChange` on both `OriginalData` and `ProposedData` — with its own passing
regression test (`GetChange_FormatsTranslationTaggedKeys_ForChangeDetailsModalDisplay`, already
in the test suite and passing). The refinement session's claim was wrong at the moment it was
written, not just stale by elapsed time — `da15caa8` predates the refinement session by 4 days.

Root cause of the error: the refinement session appears to have reasoned from PR #843's *original*
stated scope/title (or a prior knowledge doc's narrative summary of what it fixed) rather than
grepping/`git log -S`-ing current `develop` for the exact function name before writing "still
open" into a new task's Done-when criteria.

## Why the existing CROSS-TASK SYMPTOM CHECK doesn't catch this

`BuildTodoTaskPrompt`'s existing step 5 ("CROSS-TASK SYMPTOM CHECK") tells an implementer to check
whether the described defect is already absent in the code before implementing — but its framing
and examples are about a SIBLING task's fix landing in parallel. It's easy to skip this check when
the CURRENT task's own refined description already cites a specific root cause with file:line
precision and reads as authoritative — there's no obvious signal that the "Technical notes" section
itself needs the same live-code verification a bare bug report would.

## Detection Method (generalizable)

Whenever a refined task's Technical notes claim "X was NOT fixed by PR #N" or "the fix for related
task M didn't reach file/function F," before implementing:

1. `git log -p -S "<the specific function/symbol named as missing>"` against the exact file(s)
   named — not just `git log --oneline` on the file (which would show unrelated commits too).
2. If a commit surfaces, read its diff directly against the claim — a follow-up commit to the SAME
   PR after a review round is easy to miss if you only look at the PR's opening description.
3. Check whether a dedicated regression test already exists and passes for the specific claim
   ("`grep -rn "<FunctionName>" *Tests.cs`") — an existing passing test is strong evidence the gap
   is already closed.

This applies with equal force to a refinement session's own analysis as to a general bug report —
"detailed and specific" is not the same as "verified against current code."

## Implications for Jengo

- Refinement sessions (`/clickup-refinement`) should run the same live-code verification (`git log
  -S`, grep for existing tests) on their OWN "still open" claims before writing them into a task's
  Technical notes — not just when diagnosing a fresh symptom from scratch. A stale "still open"
  claim wastes an implementer's effort re-fixing something already fixed, or worse, causes them to
  skip verifying and just trust the citation.
- Implementing sessions should treat a refined task's Technical notes citing "PR #N's fix didn't
  reach codepath Y" with the same skepticism as any other unverified claim — cheap to check
  (one `git log -S`), expensive to get wrong (duplicate work, or a wrong "still open" Done-when
  criterion baked into the PR).
- When a stale claim is found, correct it in ALL the places it propagated to (the knowledge doc, the
  AgentCoordinator.cs review-prompt CAVEAT, and — if the task hasn't shipped yet — the ClickUp
  description itself), not just silently work around it in the implementation.

## Connections to Existing Knowledge

- `[[a client-translation-change-invisible-in-pending-approval-queue]]` — the specific case this
  pattern was extracted from; its own "Correction to prior knowledge" section was the thing that
  turned out to be stale.
- `[[review-synthesized-change-key-tag-leaks-into-shared-display-869eed1d8]]` — the original PR
  #843 fix this task's refinement (incorrectly) claimed was incomplete.
- Existing `feedback-memory-shipped-titles-need-live-verification` memory — same underlying
  principle ("don't trust a status label without a live check"), applied here to a refinement
  session's technical citation rather than a memory file's title.

## Actionable Takeaway

Added a CAVEAT correction to AgentCoordinator.cs's existing 869eed1d8 review-prompt block
documenting the stale claim and the lesson, so a future review/refinement pass reads the corrected
version instead of repeating the error.

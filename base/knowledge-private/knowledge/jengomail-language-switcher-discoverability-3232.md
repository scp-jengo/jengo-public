---
title: "A Playwright-verified, functioning UI control can still fail human testing on pure discoverability — trust the human's proposed redesign over re-verifying render"
source: JengoWork task 3232 ("Add a Dutch/English language switcher to JengoMail's UI"), <github-org>/jengomail
type: pattern
date_integrated: 2026-09-17
tags: [jengomail, ux-discoverability, human-testing-failed, playwright-verification-limits, dropdown-menu]
relevance_to_jengo: reusable diagnostic for any TESTING FAILED report shaped like "i dont see the button" on a feature whose first-round PR already had thorough, real-browser Playwright verification — tells the agent when to trust the human's own proposed fix instead of re-running the same verification a second time.
---

# "I don't see the button" after a fully Playwright-verified PR: it's a UX bug, not a verification gap

## Core Claims

1. A feature can be functionally correct, fully wired end-to-end (frontend + backend +
   persistence), and pass a real-browser Playwright check that clicks it, confirms the
   re-render, and confirms server-side persistence across reload — and a human can still
   report "I don't see it" in good faith. Playwright confirms the element EXISTS and WORKS
   in the DOM; it says nothing about whether a human eye would notice it among a dozen
   other same-styled controls in a busy toolbar.
2. On JengoMail's task 3232 (PR #30, merged and moved to `testing`), the language switcher
   was two small (`font-size: 12px`) text buttons ("NL"/"EN") sitting in a topnav that
   already had 9 other nav buttons plus a username and logout button — visually correct,
   fully functional, verified via Playwright, and still missed by the human tester
   (the owner) on first look.
3. When a human's TESTING FAILED comment on an already-merged, already-verified PR
   *itself proposes a concrete UI redesign* ("maybe there should be a settings menu ...
   that opens when you click on your user name"), that is the strongest possible signal
   available — stronger than any amount of re-verification of the existing control's
   visibility/CSS. Implement the proposed redesign directly rather than re-confirming the
   old control renders (it already does, that was never in question).
4. This is the `HUMAN-TESTING-FAILED-AFTER-MERGE` dispatch-prompt case in its purest form:
   the merged PR's evidence was real and the merge was real, but a human's post-merge
   comment supersedes it by definition — no amount of stale-bookkeeping reasoning should
   reconcile the task back to `testing` without addressing the new comment.

## Key Concepts

- **Functional verification vs. discoverability verification.** A Playwright script proves
  "this element exists, is clickable, and does X when clicked." It does not prove "a human
  scanning this screen for 3 seconds would find it." These are different properties and
  need different evidence — the second one genuinely needs a human (or explicit human
  feedback naming the gap), since there's no automated proxy for visual salience among many
  competing same-weight controls.
- **Redesign-shaped feedback.** Distinguish "it's broken" (needs a bug fix informed by
  re-diagnosis) from "I couldn't find it, put it here instead" (needs the exact UI change
  named, no further diagnosis required). The second kind of feedback is already the fix —
  treat it as a spec, not a symptom to investigate.

## Architecture / Mechanism

Fix shape: `frontend/src/UserMenu.tsx` (new) wraps the same `useLanguage()` hook the old
inline `lang-switch` span used, with a click-outside dropdown (pattern copied verbatim from
the repo's own pre-existing `SnippetPicker.tsx`) triggered by a button showing the
username. No backend change, no change to the per-user `GET/PUT /api/settings/language`
endpoints from the original PR — this was purely a placement/exposure fix, confirming the
underlying feature was never the problem.

## Implications for Jengo

- When a TESTING FAILED comment on a UI feature says some variant of "I don't see X",
  don't reach first for re-verifying the existing implementation's correctness (build,
  tests, even a fresh Playwright pass confirming the element renders) — that only proves
  what the merged PR already proved. Read the rest of the comment for a proposed fix shape
  first; if one exists, implement that shape directly.
- A small/subtle always-visible control competing with many same-weight siblings in a
  toolbar is a plausible discoverability risk in general, independent of this specific
  task — worth a second look on any future "add a switcher/toggle to the nav" task with
  more than ~5 existing nav items, even absent a human complaint yet.
- This is a distinct failure mode from the ITERATIVE-TESTING-FAILED OBSERVABILITY CHECK
  pattern in the TODO dispatch prompt (which is about a feature that *worked but showed no
  evidence it worked*, e.g. a hidden count). Here the feature's result WAS visible and
  correct — the trigger/entry-point itself was just easy to miss. Don't conflate the two:
  the observability fix adds *result* visibility; this fix improves *control* discoverability.

## Connections to Existing Knowledge

- `taskmanager-testing-failed-button-not-found-iam-db-ground-truth-849.md` — a structurally
  similar "i dont see the button" report, but there the root-cause fork was
  role-grant-missing vs. UI-placement; ground truth lived in an external DB. Here there was
  no such fork — the human's own comment already named the fix, no DB/role investigation
  needed.
- `a client-insights-favicon-transparent-adaptive-3055-testing-failed-overridden-as-stale-bookkeeping.md`
  — the general "a human's post-merge testing-failed comment overrides merged-PR evidence"
  principle this task also exercised.

## Actionable Takeaways

1. Converted an always-visible 2-button language switcher into a single username-triggered
   dropdown menu (`UserMenu.tsx`), reusing the existing `SnippetPicker.tsx` click-outside
   convention rather than inventing a new one.
2. For any future "add a control to a crowded topnav" task, default to a menu/dropdown
   anchored to an existing, already-noticed element (like the username) over a new
   always-visible sibling button, when the nav already has many same-weight controls.

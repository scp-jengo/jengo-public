---
title: JengoMail snippets task (1465) — when the DONE-WHEN cites an unbuilt sibling UI, wire into the closest existing analogous surface instead of blocking or duplicating
source: JengoWork task 1465 (JengoMail, board 37), TODO dispatch, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, dependency-check, prose-declared-predecessor, testability, ai-suggestion]
relevance_to_jengo: recurring shape on JengoMail (a fast-moving, many-siblings-in-flight repo) — a
  task's own Done-when references a UI surface (composer, palette) that a SIBLING task owns and
  hasn't shipped yet
---

# JengoMail 1465: reusable insertion utility wired into the existing surface, not the unbuilt one

## Core Claims

1. Task 1465's DONE-WHEN read "snippet aanmaken/bewerken/invoegen werkt in composer en palette" —
   but neither surface existed on `develop` at dispatch time: the manual mini-composer
   (`ComposeModal.tsx`) was still an OPEN, unmerged PR (#7, task 1460), and the command palette
   (task 1457) was at status `someday` with its OWN description explicitly deferring snippet-insert
   wiring to "na 1465" (after this task) — i.e. 1457 expected 1465 to ship first and be integrated
   into the palette LATER, not the other way around.
2. Blocking on 1460/1457 (per the UPSTREAM-DEPENDENCY / PROSE-DECLARED PREDECESSOR checks) would
   have been the wrong call here, the same way it would have been wrong on task 1455's "foundation
   for A/B/C" epic prose (see [[jengomail-1455-foundation-prose-not-strict-gate-for-all-siblings-1458]]):
   the task's OWN concrete AANPAK (a self-heal `Snippets` table, a CRUD controller, a UI tab, an
   agent tool) is fully buildable and testable without either sibling surface existing.
3. Resolution: build the insertion mechanism (`;afkorting` expansion + a picker button) as a small,
   decoupled, reusable unit (`snippets.ts` + `SnippetPicker.tsx`) and wire it into the CLOSEST
   EXISTING functional analogue of "compose" — here, the AI-chat textareas (`ChatDock.tsx`,
   `ChatView.tsx`), which is what the codebase's own 1460 description called the de-facto compose
   path today ("er is nog geen handmatige composer — verzenden loopt nu via send_mail-voorstellen
   van de agent"). This produces a REAL, live-testable feature today, and drops into `ComposeModal`/
   the future palette with a one-line addition once those land — not a promise, an actual property
   of the decoupled design.
4. For the "AI stelt snippets voor" sub-requirement, the obvious approach (ask the LLM to detect
   clusters of similar Sent replies) was deliberately NOT used for the clustering step itself —
   this sandbox has no `OpenAI:ApiKey` configured, so an LLM-based clustering call would have been
   as unverifiable as task 1461's own style-profile build already is here. A pure word-Jaccard +
   union-find similarity clustering (no external call) makes the DETECTION logic fully
   unit-testable via a throwaway console script with synthetic data, while the surrounding
   feature (hooked into `StyleProfileService.BuildAsync`, which already requires the LLM key for
   the profile text itself) stays consistent with the task's own framing ("onderdeel van de
   stijlprofiel-run").
5. The suggestion itself is delivered as a plain `AgentRun` (chat message, `waiting_user` status)
   rather than a new `Proposal`/`ProposalActionTypes` entry — the task description explicitly said
   "gewoon chat-voorstel, geen nieuw actietype nodig." A companion `create_snippet` agent tool was
   added as a DIRECT (non-approval-gated) tool, reasoned as low-risk/easily-reversible (a personal
   snippet library editable/deletable any time via its own UI tab) — this deviates from
   `AgentService`'s dominant "schrijvend = Proposal" convention on purpose, called out explicitly
   in the PR body so a reviewer can push back on that specific judgment call rather than it being
   silently smuggled in.

## Key Relations

- This is the SAME underlying discipline as `[[jengomail-1455-foundation-prose-not-strict-gate-for-all-siblings-1458]]`
  (don't treat prose-level "depends on X" as a uniform gate — check what the task's OWN concrete
  plan structurally needs), applied one level deeper: not just "is the blocker really required",
  but "when it genuinely isn't required yet, what's the smallest real (not synthetic) surface to
  wire the new capability into so the PR ships something a human can actually use today."
- Reinforces the environment-limitation precedent already set by task 1461 (`StyleProfileService`
  itself throws if `!_llm.IsConfigured`, unverifiable end-to-end in this sandbox, shipped anyway
  at `testing` with `test_confidence: 15`) — an honest, explicitly-stated verification gap on the
  LLM-dependent tail of a feature is an accepted norm on this board, not a reason to route to
  `feedback`, as long as everything NOT gated on that dependency is genuinely, freshly verified.

## Architecture / Mechanism

`snippets.ts` exports pure functions (`substituteVariables`, `expandTrailingShortcut`,
`insertSnippetAt`) with zero component coupling; `SnippetPicker.tsx` takes `snippets` +
`onInsert` as props only. Both are already wired into two call sites (`ChatDock`, `ChatView`) —
adding a third (a future `ComposeModal`) is copy-pasting the same 3-line `useEffect`/`handleInputChange`
block, not a redesign.

`SnippetSuggestionService.FindLargestCluster` (word-Jaccard + union-find over `HashSet<string>`
token sets, threshold 0.55, min cluster size 3) is a `public static`, dependency-free method —
verified against 3 synthetic scenarios (a real cluster of 4, no pattern at all, exactly 2 similar
which is below the size floor) via a throwaway console project referencing nothing but the copied
algorithm body, deleted after the check. Same "isolate the pure logic into something a scratch
harness can call directly" instinct as the various `headless-verify-*` patterns already catalogued
in `jengo-system-private/CLAUDE.md`, just applied to a brand-new algorithm rather than an existing
endpoint.

## Implications for Jengo

On JengoMail specifically (many small, fast-shipping sibling tasks, each adding one composer/agent
surface at a time), expect this shape to recur: a task's Done-when will keep citing a UI surface
that a numerically-adjacent sibling task owns and hasn't merged yet. The check is always the same
two-part question: (1) does THIS task's own AANPAK structurally need the sibling's artifact, or
just its FUTURE UI slot; (2) if just the slot, is there an existing, real, in-repo surface serving
the same functional role today that the new capability can be honestly wired into. Only escalate to
`blocked`/`needs input` when the answer to (1) is genuinely yes (e.g. a DB column/schema the
sibling's migration alone would create).

## Connections to Existing Knowledge

- [[jengomail-1455-foundation-prose-not-strict-gate-for-all-siblings-1458]] — same underlying
  discipline, prior confirmed instance on the same board.
- [[jengomail-dev-auth-bypass-sqlite-seed-verify]] — same dev-auth-bypass + SQLite-seed technique
  reused here for the SnippetsController CRUD verification.
- `jengo-system-private/CLAUDE.md`'s `headless-verify-*` catalogue — the throwaway-console-script
  technique for isolating a pure algorithm applies the same underlying instinct as those entries,
  worth cross-referencing next time a similar "can't reach the real environment, can I at least
  test the pure logic" situation comes up outside JengoMail.

## Actionable Takeaways

- When a JengoMail (or any fast-multi-sibling-PR-repo) task's Done-when names a UI surface owned by
  another task, check that other task's OWN description for explicit sequencing language ("na
  <this task>") before assuming a blocking dependency — the sibling may be deliberately sequenced
  to consume THIS task's output later, not gate it.
- When a "detect a pattern and suggest X" AI feature is requested in an environment with no
  configured LLM key, prefer a deterministic detection algorithm over an LLM call for the DETECTION
  step specifically — it's usually enough for the described behavior, and it's the difference
  between a feature that's actually testable this session versus one you can only claim "should
  work."

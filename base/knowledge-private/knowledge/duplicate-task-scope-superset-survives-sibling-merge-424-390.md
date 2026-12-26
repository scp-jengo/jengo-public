---
title: A task diagnosed as a duplicate can still have real, unshipped scope once the sibling merges
date: 2026-08-31
tags: [duplicate-detection, scope-diffing, clickup, coachingplatform, task-424, task-390]
---

## Pattern

Two tasks describing "the same feature" are not always exact duplicates — one can be a strict
subset of the other's wording. When the narrower sibling ships first, the wider task is NOT
automatically resolved; the remainder is real, agent-doable work, and its own PR usually names
the gap explicitly.

Confirmed on JengoWork task 424 (coachingplatform, "Echte RAG-embeddings voor de kennisbank")
vs. sibling task 390 ("Kennisbank: chunk-embeddings en vector-retrieval per tenant"). Both were
flagged as duplicates of each other by a prior session and set to `needs input` pending a human
call on how to split scope — see [[duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated]].
the owner's only reply was "wait for the other one to finish, then look at this one" — not a
scope split, not a close-as-duplicate.

390 shipped first (PR #16), and its own PR body was explicit about what it left out:

> `ToetsAiEndpoints`/`TrainingAiEndpoints` still call the original `KennisbankTekst` —
> unchanged, out of this task's stated scope (publieke chat + driehoekschat only).

424's description said "chat **en analyses** halen top-K relevante chunks op" — the word
"analyses" was never covered by 390's scope at all. So 424 was not a pure duplicate to close;
it was a superset whose non-overlapping slice (the analyses side) was still fully unimplemented
after the sibling merged.

## How to detect this instead of just closing as duplicate

1. Once a sibling's PR is confirmed merged, don't stop at "sibling shipped, mark this
   resolved." Diff the two tasks' own wording for words/phrases one has that the other lacks.
2. Read the merged PR's own body for an explicit deferred-scope admission (`"out of this
   task's stated scope"`, `"unchanged"`, `"not covered here"`) — this is usually a precise,
   already-identified pointer to exactly what remains, cheaper than re-deriving it from a grep
   of the whole codebase.
3. Grep the codebase for the OLD pattern the sibling replaced (here: the legacy
   `KennisbankEndpoints.KennisbankTekst` call) — every remaining call site is a candidate for
   the superset task's remaining scope.
4. Not every remaining call site necessarily belongs to the superset task's own wording though
   — cross-check each one against the SPECIFIC words the superset task used, not just "did the
   sibling's replaced method still get called here." On this task, several other call sites
   (`DeelnemerEndpoints`, `PlanStapEndpoints`, `PersoonlijkeTekstEndpoints`, a separate
   `/api/intake-chat`) also still used the old pattern but matched neither "chat" nor
   "analyses" in any literal sense (they're plan-generation / motivational-text features) —
   left out of scope and named as a follow-up candidate instead of silently absorbed.

## Bonus: a code doc-comment corroborated the scope call

The `KennisDocument` model's own XML doc comment read: `"Eén kennisbank-document (chunk) van
de tenant: bron voor chat, content **en analyses**."` — the exact same "chat en analyses"
phrasing as the task description, independently confirming that "analyses" (specifically the
AI-generated test-result analysis, `ToetsEndpoints.GenereerAnalyse` / "TESTANALYSE") was always
intended to be a first-class consumer of the tenant's kennisbank, not a task-description fluke.
When a model/type doc-comment uses the same word as a task's own wording, treat it as
corroborating evidence for scope, not just incidental phrasing.

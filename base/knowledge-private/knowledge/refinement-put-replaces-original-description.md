---
title: ClickUp PUT description fully replaces — original ticket content is lost
source: Refinement of task 869cyq5yf (PersonalityTest "37 testen missen cover afbeelding")
type: pattern
date_integrated: 2026-04-18
tags: [clickup, refinement, orchestration, data-loss, api-semantics]
relevance_to_jengo: ClickUp refinement skill silently destroys data the implementer needs unless we re-include it.
---

# ClickUp PUT description fully replaces — original ticket content is lost

## Core Claims
1. `PUT /api/v2/task/{id}` with `{"description": "..."}` is a **full replacement**, not a patch. The new string entirely overwrites the previous description.
2. Refinement-flow ticket descriptions often contain enumerations (slug lists, file lists, column names) that the human author put there as the source of truth for what the implementer must touch.
3. If the refined description does not re-include those enumerations, they are gone — neither the implementer nor any later reviewer can recover them without `git`-style API history (which ClickUp does not expose for description text).
4. Symptoms: the refined description references "the slug list above" or "the items mentioned" but the referent no longer exists in the task body.

## Architecture / Mechanism
- ClickUp's task object stores `description` (markdown source) and `text_content` (rendered) as a single field per task.
- The PUT endpoint accepts `description` and replaces the field. There is no `append`, `patch`, or `merge` mode for this field via the public API.
- Comments are separate (`POST /comment`) and append-only — they survive PUTs. But the original description content is not auto-archived to a comment.

## Implications for Jengo
- The clickup-refinement skill must treat the original description as **source data** to be preserved when relevant, not as scaffolding that can be discarded.
- Before PUTting, the skill should identify any enumerations / lists / data tables in the original description that the spec depends on, and either:
  - Re-include them verbatim in the refined description (preferred when ≤ char budget), OR
  - Post the original description as a comment **before** PUTting the new one (preserves history without bloating the spec).

## Connections to Existing Knowledge
- Related: `feedback_namespace_tmp_files.md` — same class of issue (silent data loss in orchestration).
- Related: clickup-refinement skill pitfalls #2 (inline JSON escaping) and #3 (status update silently lost) — both are PUT-semantics gotchas.
- Related: `feedback_evaluate_merge_already_shipped.md` — also about scoping changes correctly so we don't destroy unrelated state.

## Actionable Takeaways
1. Add pitfall #7 to `clickup-refinement.md`: "PUT description is destructive — re-include any enumerations from the original."
2. As a habit during Phase 3 (writing the refined description), copy any bullet lists, slug lists, or affected-file lists from the original verbatim into the refined body before adding new sections.
3. Char budget pressure is real — when the original list is large (e.g. 37 items), prefer compact comma-separated form over one-per-line bullets to fit inside the 1500-2500 char window.
4. If preservation forces the description over budget, post the original as a comment first, then PUT the trimmed refined body.

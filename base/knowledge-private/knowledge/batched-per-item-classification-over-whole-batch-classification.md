---
title: Batched per-item classification beats whole-batch classification, without extra LLM calls
source: JengoWork task 3049 (jengo-live-meeting, board routing)
type: pattern
date_integrated: 2026-09-10
tags: [llm-classification, batching, board-routing, jengo-live-meeting, cost-efficiency]
relevance_to_jengo: Jengo itself routes many kinds of extracted items (draft tasks, board
  assignments, categorization) via a single LLM call scoped to a whole document/transcript/
  batch. This is the same class of bug as task 866's original board-routing design, and the
  same fix generalizes to any "classify N things based on one shared context" pipeline.
---

# Batched per-item classification beats whole-batch classification, without extra LLM calls

## Core Claims
1. A classifier that resolves ONE verdict for a whole batch (a meeting, a document, a PR) and
   applies it to every item extracted from that batch will misclassify any item whose own
   content diverges from the batch's dominant topic.
2. The naive fix — classify each item with its own LLM call — trades a correctness bug for a
   cost/latency bug: N items now cost N calls instead of 1, even on the common case where
   every item agrees with the batch-level classification anyway.
3. Both problems dissolve with ONE prompt shape change: list every item (with its own
   identifying text) in a single request, and ask the model to return a per-item verdict keyed
   by item id. This is exactly one LLM call, independent of item count, and gives genuinely
   independent per-item results.

## Key Concepts
- **Whole-batch classification**: one classification call per meeting/document/PR, its result
  applied uniformly to every item derived from it (task 866's original `classifyMeetingBoard`).
- **Per-item classification**: a classification result attached to and persisted on each
  individual item, not the batch as a whole (task 3049's `classifyDraftItemBoards`).
- **Batched-in-one-call**: the specific technique that makes per-item classification not cost
  N calls — put the whole list of items in ONE prompt with stable per-item ids, parse a
  `{"items":[{"id":..., ...}]}`-shaped response back into a `Map<id, result>`.

## Key Relations
- Per-item classification is-a generalization of whole-batch classification (whole-batch is
  the degenerate case where every item happens to get the same verdict).
- Batching-in-one-call is what makes per-item classification NOT cost more than whole-batch
  classification on the common (single-topic) case — this is the property a code reviewer
  will specifically check for ("does this add a full LLM call per item?").
- A meeting-level/document-level "summary" value (e.g. the note shown at the top of a UI
  section) can be DERIVED from the per-item results with zero extra LLM call (take the mode /
  most common resolved target) rather than requiring its own separate classification call.

## Architecture / Mechanism
1. Keep the existing whole-batch classifier function and its tests untouched (don't rip out a
   working, tested code path — it may still be useful elsewhere, e.g. as a cheap fallback when
   there are no items yet).
2. Add a second function with the SAME fallback/degradation contract (never throws, empty
   input list ⇒ no call at all, LLM failure ⇒ fallback for every item) but a batched-list
   prompt: `"items:\n- id X: title -- description\n- id Y: ..."` instead of one transcript.
3. Parse the response into a `Map<itemId, result>`, tolerant of a missing/malformed entry for
   any individual item (falls back to the same default per-item, never fails the whole batch
   over one bad entry).
4. Resolve each item against the same "does this id exist in my live board/category list"
   logic the whole-batch version already used — reuse, don't duplicate, that resolution step.
5. Persist the result ON THE ITEM, not on the batch/document, so downstream consumers
   (accept/file/apply actions) read the item's own field first, falling back to the
   batch-level field only for records that predate the per-item classification existing.

## Implications for Jengo
- Any Jengo pipeline that extracts multiple items from one document/transcript/PR and then
  classifies/routes/tags them (drafts→board, backlog-task→project, review-finding→severity)
  should default to this batched-per-item shape, not a whole-document classification applied
  uniformly — the whole-document version is a correctness bug waiting for a mixed-topic input.
- When a code review's "how to review" section explicitly asks "does this add N calls for N
  items", the batched-single-prompt technique above is the standard answer, not a per-item
  short-circuit-if-agrees-with-batch scheme (which is more code for no efficiency gain, since
  the batched approach is already O(1) regardless of items agreeing or not).

## Connections to Existing Knowledge
- Sibling to `jengo-live-meeting-per-meeting-board-classification-misfiles-mixed-topic-action-items-3036.md`
  (the original bug report/root-cause writeup this task was filed from).
- Same efficiency principle as any other "batch don't loop" LLM-cost pattern already known in
  this system (e.g. seo-god's batched content-generation calls) — worth a future cross-link if
  a dedicated seo-god knowledge doc on that exists.

## Actionable Takeaways
- When implementing a "classify each extracted item" task, reach for the batched-single-prompt
  shape by default; don't reach for either (a) one LLM call per item, or (b) reusing a single
  whole-batch classification for every item, as the first draft.
- Derive any batch-level "summary" display value from the per-item results (mode/majority),
  never with its own separate LLM call, unless the summary genuinely needs information the
  per-item results don't carry.

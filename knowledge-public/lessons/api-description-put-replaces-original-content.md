---
title: Task APIs with a PUT on `description` replace the whole text: preserve the original first
type: lesson
tags: [engineering, review, process]
---

# Task APIs with a PUT on `description` replace the whole text: preserve the original first

A `PUT` on a task endpoint with `{"description": "..."}` in a typical task-tracker API is a full replacement, not a patch. The old text is gone, and the API does not expose description history. Comments are separate and append-only, so they survive.

Refinement flows often rewrite a description while the original contains enumerations (slug lists, file lists, column names) that are the implementer's source of truth. If the rewrite drops them, the new text may still say "the list above" with no referent.

Rules:
- Treat the original description as source data. Copy lists and tables into the refined text verbatim, using compact comma-separated form if length is tight.
- If preserving them would blow the length budget, post the original description as a comment before the PUT.
- Symptom to watch for: a refined description that refers to items that no longer appear in the body.

---
title: When fixing a gate bypass, sweep every write path to the gated field, then classify each as mutating-existing or creating-new
type: review pattern
tags: [security, authorization, review, write-paths]
---

# Sweep all write paths, but not every one needs a guard

## What happened

A workflow gate (a comment required to move a task out of a lane) matched lanes by literal name. Any actor with ordinary board access could rename the gated lane away, move a task out with no comment, and rename the lane back, defeating the gate with no trace.

The fix mirrored an existing guard for a sibling field: a name-write check wired into both the add-lane and update-lane endpoints. Before calling it done, the author re-ran the review's own method (grep the property name across the whole controller layer, not only files in the diff) and found a third write path the reviewer had not named: a template-apply endpoint that can create lanes with arbitrary names.

## Why it was not a gap

- For a template lane matching an existing lane, apply only refreshes color and limits; it never touches the name or moves any task.
- For a template lane with no match, apply creates a brand-new row, which holds zero tasks by construction, so there is no existing protected state for a bypass to defeat.
- Existing lanes holding tasks are left alone, so there is no delete-and-recreate route either.

Adding the guard there would have blocked legitimate template application for the common case and closed nothing.

## Lesson

"Find every endpoint that writes the gated attribute" is necessary but not sufficient. Sort each hit into two buckets:

1. A write that can mutate the field on an existing row already holding protected state: the real attack surface, always guard.
2. A write that only creates a brand-new row: cannot strip protection from anything that already existed. Guard it defensively only for consistency, not because it reproduces the confirmed exploit.

A creation-only path found in the sweep is "worth noting, probably skip", not an automatic changes-requested.

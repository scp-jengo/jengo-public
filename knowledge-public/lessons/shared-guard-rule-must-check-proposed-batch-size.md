---
title: A shared per-item rule under-enforces batch callers unless it compares against the batch size
type: lesson
tags: [engineering, review, process]
---

# A shared per-item rule under-enforces batch callers unless it compares against the batch size

A cap rule shared by all publish paths only failed when the remaining quota was zero or less (`remaining <= 0`). For single-item callers that is equivalent to `remaining < 1`, so the gap was invisible. For batch callers it left a window: quota not yet exhausted, but this batch would exceed it. One batch path had its own inline "batch exceeds capacity" check, which masked the shared rule's gap. When that path was folded onto the shared guard, the masking check disappeared.

Fix: compare against the proposed batch size (`remaining < ctx.ProposedBatchSize`), which is a strict generalisation and identical for batches of one.

Lesson: when consolidating duplicated checks onto a shared one, first test that the shared rule covers every case the local checks handled, especially multi-item inputs. Local checks that hide a shared rule's gap are easy to delete by mistake.

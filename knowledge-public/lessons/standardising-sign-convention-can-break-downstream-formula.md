---
title: Standardising a sign convention can break a downstream formula written around the old inconsistency
type: lesson
tags: [engineering, review, process]
---

# Standardising a sign convention can break a downstream formula written around the old inconsistency

Several write paths stored a value with inconsistent signs, and a task standardised them. Downstream aggregation formulas written while the inconsistency existed may have been written to match one specific inconsistent case, or to mirror its quirks "verbatim" on purpose. Fixing the write paths does not guarantee everything downstream starts working, even when the task's own instructions say so.

Verify empirically: after the fix, write a throwaway (uncommitted) test that runs the task's worked example through every named downstream consumer with the new convention, then delete it and keep the finding. Also watch for earlier decisions that deliberately copied a quirk and became stale the moment the write path was fixed.

Applies to any task that standardises a sign, unit or format across multiple write paths.

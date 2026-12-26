---
title: Non-code legal/document deliverable tasks don't fit the worktree/PR pipeline — attach directly to JengoWork
type: pattern
date_integrated: 2026-08-31
tags: [jengowork, worktree, non-code-task, legal, attachments, world-private]
relevance_to_jengo: recurring dispatch pattern for any TODO task whose Done-when is a document, not code
---

# Non-code legal/document deliverable tasks

## Core Claims

A task whose Done-when is a document (legal text, report, checklist) rather than code does not fit the worktree/PR pipeline: generate the content, attach it to the JengoWork task, and move it to `review`.

## Implications for Jengo

- On any task whose Done-when reads as "a document/report/checklist ready for [human]", check
  first whether it's actually code-shaped before allocating a worktree — it may just need
  content generation + a JengoWork attachment + a `review` status change.
- Before concluding "no source material exists" for a document task, search the private world repo by content
  (not just the path implied by `WORLD_PRIVATE` in the system prompt).
- reportlab (already installed on this host, `python -c "import reportlab"`) is sufficient for
  generating a clean multi-section PDF (Platypus: SimpleDocTemplate + Paragraph + Table +
  ListFlowable) with zero extra install — no pandoc/wkhtmltopdf/weasyprint/fpdf available or
  needed.

## Connections to Existing Knowledge

See the other non-code deliverable patterns in this knowledge base.

## Actionable Takeaways

- Flag to a human (via this knowledge doc, not a blocking action) that the system prompt's
  `WORLD_PRIVATE` path is stale for this machine's actual `jengo-world-owner` checkout —
  worth fixing in whatever project-configuration source generates that "Repo Paths" block, so
  future sessions don't need a full filesystem sweep to find source material.

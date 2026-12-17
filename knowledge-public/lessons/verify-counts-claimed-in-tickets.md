---
title: Verify counts claimed in a ticket with a grep before putting them in the spec
type: lesson
tags: [engineering, review, process]
---

# Verify counts claimed in a ticket with a grep before putting them in the spec

A ticket said "16 placeholder tests all use the same generic cover image" and listed 16 names. A grep for the exact image URL across the seed files returned 14 matches. Two already had distinct images. Worse, the exploration sub-agent had reported line numbers for those two files that did not contain the match: it had pattern-completed plausible output.

Claims of the form "N files do X" or "all M items share Y" are often off by a few, because the writer counted from memory or an older snapshot.

Rules:
1. Verify any count in a ticket with a direct grep against the named artifact before repeating it in the spec.
2. Spot-check at least two entries from any sub-agent's file-level report.
3. If the verified count differs, say so in the spec as an "Audit:" line instead of silently correcting it. The discrepancy is useful context for the implementer and the ticket author.

---
title: A bounded audit log must not be flushable by one request, and readers must span rotated files
type: pattern
tags: [security, audit-log, rotation, review]
---

# Bounded audit logs

## Non-obvious findings

1. Batching understates attack cost. If an endpoint accepts a batch array with no size cap, one request can write enough oversized entries to rotate the log and delete all earlier history. A ticket counting requests understates this.
2. Retention is invisible to the readers. If the reader reads only the live file, right after a rotation it returns an empty trail although the rotated file holds the history. "Keep more generations" only helps if the reader spans them.
3. Capping one field is not enough. A flood of ordinary calls rotates the file just as well. Real protection needs separation: allowed mutating calls get a protected budget, read-only and denied lines go elsewhere. Denials must not share the protected budget, because any token holder can generate them at will.
4. Padding defeats first-N-characters truncation. Cap each declared argument individually and store a hash and byte length of the raw arguments, so a long dummy property cannot push the meaningful fields out of the record.

## Reuse

For any "bounded log can be flushed by an attacker" finding: check whether the endpoint batches, check whether the reader sees every retained generation, and split evidence from noise instead of only raising caps. Out of scope residual risk: a privileged operator flooding their own calls; off-box shipping and hash chaining.

# A bounded audit log must not be flushable by one request, and readers must span rotated files (refined, 2026-10-19)

Security-scan intake (medium). Refined to a spec. The scan checkout was behind the develop branch, so the finding was verified
against develop.

## Non-obvious findings

1. **Batching understates attack cost.** If an endpoint accepts a batch array with no size cap, one request can write enough
   oversized entries to rotate the log and delete all earlier history; a ticket counting requests understates this.
2. **Retention is invisible to the readers.** If the reader only reads the live file, right after a rotation it returns an empty
   trail even though the rotated file holds the history. "Keep more generations" is only useful if the reader spans them.
3. **Capping one field is not enough.** A flood of ordinary calls rotates the file just as well. Real protection needs
   separation: allowed mutating calls get a protected budget; read-only and denied lines go elsewhere. Denials must not share the
   protected budget, because any token holder can generate them at will.
4. **Padding defeats first-N-chars truncation.** Cap each declared argument individually and store a hash and byte length of the
   raw arguments, so a long dummy property cannot push the meaningful fields out of the record.

## Reuse

For any "bounded log can be flushed by an attacker" finding: (a) check whether the endpoint batches, (b) check whether the
reader sees every retained generation, (c) split evidence from noise instead of only raising caps. Residual risk out of scope: a
privileged operator flooding their own calls; off-box shipping and hash chaining.

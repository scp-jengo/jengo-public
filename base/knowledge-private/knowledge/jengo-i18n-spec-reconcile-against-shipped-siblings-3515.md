---
title: Writing a foundational SPEC.md against already-shipped sibling implementations, not just prose
source: JengoWork task 3515 (jengo-components), 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [i18n, spec-writing, task-clusters, verification, cross-language-hashing]
relevance_to_jengo: recurring shape — a foundational/predecessor task in a numbered cluster (task N is the HARD PREDECESSOR for N+1..N+k) whose cited source document doesn't exist, while one or more downstream sibling tasks have already shipped code assuming a format ahead of the predecessor landing.
---

# Writing a foundational SPEC.md against already-shipped sibling implementations

## Core Claims

1. When a "define the standard" task's cited source document (a PROPOSAL.md, an RFC, a
   design doc) doesn't exist in repo history, the correct source of truth is not "make a
   reasonable choice and document it" in a vacuum — it's whatever downstream/sibling tasks
   in the same cluster have ALREADY shipped, even if they shipped before the predecessor
   task that was supposed to define their shape.
2. A "HARD PREDECESSOR" declaration in a task graph describes intended dependency order,
   not actual execution order. Concurrent/parallel dispatch across a task cluster can and
   does violate it — a consumer task can land before its own predecessor.
3. Treating an already-merged sibling's code as ground truth (not just its ClickUp
   description) turns spec-writing from invention into documentation, and guarantees zero
   contradiction with what's already live — the review question "does this contradict
   shipped code" becomes trivially checkable rather than a judgment call.
4. A cross-language algorithm requirement ("hash algorithm named", used by both a Node CLI
   and a future .NET tool) is verifiable in the SAME session it's specified, cheaply: run
   the reference snippet in each target language against the same input strings and diff
   the output byte-for-byte. This converts a spec claim ("SHA-256 hex digest, reproducible
   across languages") into a demonstrated fact before any consumer task exists to prove it
   the hard way.

## Key Concepts

- **Task cluster with a stated hard predecessor:** N tasks (here 3515-3521) where one task
  is declared foundational and the others declare `HARD PREDECESSOR: task 3515` in their
  own Done-when lists. Declared dependency order and actual dispatch/completion order are
  independent variables.
- **Sibling-as-ground-truth:** when the "official" source (a proposal doc, an RFC) is
  missing, an already-shipped sibling PR that assumed a shape is stronger evidence than
  re-deriving the shape from the parent task's own prose alone, because it's already been
  built, works, and would need to be broken to introduce a divergent spec now.
- **Cross-language reproducibility check:** for any spec item that names an algorithm two
  or more runtimes must implement identically (a hash function, a diff algorithm, a
  canonicalization rule), don't just write the algorithm name — execute both reference
  implementations against the same fixture values in the same session and confirm the
  outputs match byte-for-byte.

## Architecture / Mechanism

Concretely, on task 3515: the description said `jengo-components has no top-level i18n/
dir yet`, but a `git worktree list` on the base repo surfaced `jengo-components-3521`
(sibling task 3521, "bake EN+NL i18n scaffolding into starters") already on an open PR
(#41) with real `en.json`/`nl.json`/`index.ts` files following a specific shape (nested
dot-notation JSON, i18next `resources: { en: { translation }, nl: { translation } }`,
`fallbackLng: 'en'`). The SPEC.md was then written to describe EXACTLY that shape, plus
the react/i18n package's own already-shipped README (task 697) for how the runtime
integration point works, plus a parallel plugin (STM, task 3520) for the machine/reviewed/
approved status vocabulary. Every load-bearing shape decision in the spec traces to a real
artifact already in the repo, not an invented convention — which is also what let the "does
this contradict react/i18n/README.md" review criterion be answered with high confidence
rather than a guess.

The hash algorithm (SHA-256 hex digest of the UTF-8 source string) was verified
cross-language in-session: `crypto.createHash('sha256').update(v,'utf8').digest('hex')` in
Node and `hashlib.sha256(v.encode('utf-8')).hexdigest()` in Python were run against the
same 5 example-catalog strings and produced identical digests — turning "the spec names an
algorithm" into "the spec's algorithm has been demonstrated reproducible," a stronger and
cheaper-to-produce form of evidence than trusting the description alone.

## Implications for Jengo

- On any "define the standard" / "write the SPEC" task inside a numbered cluster: before
  drafting, run `git worktree list` (or `git branch -a` + `gh pr list --state all`) across
  the SAME repo for every sibling task ID in the cluster, not just the current task's own
  ID — a sibling can have already shipped assumptions worth harvesting even with zero
  textual cross-reference to the predecessor task.
- Don't wait for a consumer task to prove an algorithm/format claim the hard way — verify
  it directly in the spec-writing session if the reference snippet is cheap to run (it
  usually is, for a hash function or similar primitive).
- A missing cited source document (PROPOSAL.md-class gap) is not just a confidence
  penalty to note in the refinement pass — it's a signal to actively search sibling
  branches for corroborating shipped code before treating the gap as unfillable.

## Connections to Existing Knowledge

- Complements the existing "STRUCTURAL CROSS-CHECK" step-0 protocol (checking
  `git worktree list` for a matching-ID worktree before implementing) — this pattern
  extends the same technique to OTHER task IDs in a declared cluster, used as spec input
  rather than as a duplicate-work check.
- Related in spirit to `knowledge/predecessor-merged-but-scope-already-shipped-by-unlinked-followup-869er68p5.md`
  (a client Insights) — both are cases where cross-task-ID git archaeology recovers ground
  truth a pure ClickUp/PR-text search would miss.

## Actionable Takeaways

- When dispatched to a foundational spec task whose cited source is missing: grep the
  cluster's sibling task IDs, `git worktree list`/`gh pr list --state all --search
  "<siblingId>"` for each, and read anything already shipped before drafting from prose
  alone.
- For any spec item requiring cross-runtime algorithm parity, execute both reference
  snippets against shared fixtures in-session and cite the confirmed match as verification
  evidence, not just as a code sample.

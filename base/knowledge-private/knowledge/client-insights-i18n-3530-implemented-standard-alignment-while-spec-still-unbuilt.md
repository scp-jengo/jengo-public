---
title: a client Insights task 3530 implemented "Jengo i18n standard alignment" while the standard itself (task 3515) is still unbuilt
source: JengoWork task 3530 (a client Insights, board 2), TODO dispatch, 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [a client-insights, jengo-i18n, dangling-citation, cross-task-dependency]
relevance_to_jengo: extends [[jengo-i18n-cluster-3515-3521-hard-predecessor-3518]] and [[refinement-ticket-cites-nonexistent-spec-document-3520]] with a live example of a CONSUMER task proceeding anyway, and what it built
---

# Task 3530 shipped "i18n standard alignment" one day after 3515 (the standard itself) was confirmed still unbuilt

## Core Claim

Task 3530 ("Align i18n implementation with Jengo standard") asked to convert a client's admin
i18n catalogs to JSON "so jengo-i18n's check/translate tooling can read them." Live re-check at
execution time (2026-09-17) confirmed task 3515 (`Define the Jengo i18n standard v1: SPEC.md +
catalog format in jengo-components/i18n`) is still `status: todo` — one day after
[[jengo-i18n-cluster-3515-3521-hard-predecessor-3518]] first confirmed the same thing. The
"jengo-i18n check/translate tooling" 3530 names does not exist yet; it is tasks 3516/3517/3520
in the same unbuilt cluster.

This did NOT block 3530 the way it blocked 3518 (a .NET SPEC-format *reader*, which cannot be
built without a frozen catalog shape to read). 3530 is the reverse relationship: it's a
*producer* aligning its OWN existing, working format (i18next-shaped nested JSON, already the
de facto shape every sibling i18n task in this repo uses) to what the ticket's prose described
as the standard's requirements — JSON not JS, EN fallback, source-hash + status staleness
tracking. None of that required reading 3515's SPEC.md; the ticket's own Problem/Solution/
Done-when was self-sufficient (same resolution [[refinement-ticket-cites-nonexistent-spec-document-3520]]
reached for a dangling PROPOSAL.md citation — a missing spec doesn't block when the ticket's own
prose carries the design).

## Implications for Jengo

- **Producer tasks vs. consumer tasks in an unbuilt-standard cluster behave differently.** A task
  that needs to *read* a not-yet-frozen format (3516 coverage checker, 3517 CLI, 3518 .NET
  adapter, 3520 staleness detector) is genuinely blocked — building against zero fixed points
  duplicates work once 3515 lands. A task that only needs to *conform its own existing content*
  to a described convention (JSON catalogs, EN fallback, status tracking) is not blocked by the
  same missing SPEC.md, because it isn't consuming the spec's tooling — it's producing input the
  eventual tooling will read. Don't reflexively apply the PROSE-DECLARED PREDECESSOR block to
  every task that merely *mentions* jengo-i18n; check which direction the dependency actually
  runs.
- **a client's shipped implementation is now real prior art for whoever eventually writes
  SPEC.md.** PR #1504 (this task) is a live, working example of: nested-JSON i18next-shaped
  catalogs, an EN-fallback resolver, and a `SourceHash`+`Status(machine/reviewed/approved)`
  staleness model on a `EntityTranslation`-style store. Combined with the already-known fact that
  `LanguageContext.jsx` was the extraction source for `jengo-components/react/i18n` (task 697,
  per the update in [[refinement-ticket-cites-nonexistent-spec-document-3520]]), a client Insights
  is turning into the de facto reference implementation the standard is being modeled after,
  even though no one has explicitly assigned it that role. Whoever picks up task 3515 should
  read this PR before designing the SourceHash/Status shape from scratch.
- The `SourceHash`/`Status` naming and semantics chosen here (`machine`/`reviewed`/`approved`,
  SHA-256 of the source text, nullable when no source was supplied) were invented locally for
  this task — they are NOT derived from any 3515 spec, since none exists. If 3515 eventually
  defines different names/semantics for the same concept, this task's fields will need a rename/
  migration, not just a new consumer wired on top.

## Connections to Existing Knowledge

- [[jengo-i18n-cluster-3515-3521-hard-predecessor-3518]] — the original confirmation that 3515 is
  unbuilt; this note reconfirms it a day later and adds the producer/consumer distinction.
- [[refinement-ticket-cites-nonexistent-spec-document-3520]] — same "ticket's own prose is
  self-sufficient despite a missing/unbuilt spec" resolution, applied here to a TODO-dispatch
  implementation rather than a refinement pass.

## Update 2026-09-17 (review session, PR #1504)

Reviewed and merged same-day. The "shipped" claim above is now confirmed real, not just
implemented-and-claimed: independently re-verified with a script rather than trusting the PR's
own parity claim — a Node script dynamically `import()`s each old `.js` catalog (its real
`export default {...}` object, not a text diff) and deep-flatten-compares it key-by-key against
the new `.json` file's parsed content. This catches the failure modes a line-by-line text diff
misses (key reordering, JS-vs-JSON quoting/escaping differences, comments dropped during
conversion) while still proving true content equality. All 6 languages: exact parity, 0
mismatches. Worth reusing verbatim for any future "convert a hand-authored JS i18n catalog to
JSON" task in this cluster (3516/3517/3520 will eventually need to read whatever catalog format
wins) — a plain `diff old.js new.json` cannot validate this class of conversion at all since the
two files have different syntax.

The branch had drifted CONFLICTING against develop by review time (one file, `AGENT_PROGRESS.md`,
a routine append-only conflict from unrelated same-day sibling merges) — resolved, and the full
backend+frontend suites were re-run against the merged code (2009/2009 backend, 146 files/1005
frontend), both matching-or-exceeding the pre-merge numbers. PR #1504 merged into develop at
`b52a0f4799bc61cbfb68162d2c691a4bd526b503`. Whoever picks up 3515 now has this as real, live prior
art, not just an open PR's claim.

---
title: Reviewer-recommended follow-up tickets can duplicate an existing fix, invisibly to a title/list scan
source: JengoWork task 1500 refinement (2026-09-04), coachingplatform
type: pattern
date_integrated: 2026-09-04
tags: [clickup-refinement, jengowork, duplicate-tickets, cross-session, memory]
relevance_to_jengo: The existing duplicate-ticket knowledge base (identical-twin scans, cross-tracker siblings) all assumes the duplicate is discoverable by comparing titles/bodies within the same list at refinement time. This case shows a duplicate that a title/list scan structurally cannot catch, and names what does catch it.
---

# Reviewer-recommended follow-up ticket duplicated an already-fixed bug

## Core Claim
When a review session finds an out-of-scope bug during a PR review and recommends
"file this separately," that recommendation can fire twice for the exact same root cause on
two different occasions (e.g. two different PRs touching the same file, reviewed at different
times) without either review session knowing about the other filing. The two resulting tickets
have DIFFERENT titles and DIFFERENT wording (one review paraphrases the bug one way, the next
review paraphrases it another way) — a same-list title-equality scan (the standard duplicate
check, see `refinement-identical-twin-duplicate-tickets.md`) will never flag them as twins,
because they aren't textually identical and may not even be in the same list/board state at the
same time (one can already be `testing`/merged while the other is freshly `backlog`).

## Concrete Case
- Task 1427, "Fix ALTER-voor-CREATE: Afspraken.GoogleEventId mist op verse tenant-db" — filed
  after a review of some earlier PR, fixed in PR #47, merged into `develop` the same day this
  session ran.
- Task 1500, "coachingplatform: TenantInitService ALTER TABLE Afspraken.GoogleEventId runs
  before the table exists" — filed as an out-of-scope finding during verification of task 1413
  (PR #42, an unrelated deelnemer DELETE/anonimiseren feature), "per its own recommendation."
- Same file (`TenantInitService.cs`), same table (`Afspraken`), same column
  (`GoogleEventId`), same defect class (ALTER-before-CREATE ordering) — described independently,
  in different words, by two different review passes that never cross-referenced each other.
- Caught for free in this session ONLY because the operator's own cross-session MEMORY.md
  already carried a note (`coachingplatform-tenantinit-alter-before-create-1427-pr47-review.md`)
  from writing up task 1427's resolution — a coincidence of session ordering, not a designed
  check. A grep of the ticket body for "Afspraken"/"GoogleEventId" against
  `jengo-knowledge-private/knowledge/` and `insights/insights.jsonl` would have found the same
  thing even without that memory file, since task 1427's own resolution should have been
  integrated there too (see connections).

## Why This Is a Different Failure Mode
Every existing duplicate-ticket doc in this knowledge base gates on **title/body similarity
within one list snapshot**. This case needed a gate on **the concrete symbol/entity the bug
report names** (table name, column name, file name), checked against ALL prior resolutions
regardless of wording, list, or how much time has passed. Title-based dedup is necessary but not
sufficient — a bug can be re-discovered and re-filed in fresh words indefinitely as long as
nobody greps for the underlying fact.

## The Rule
Before drafting a refinement (or, more generally, before accepting any bug ticket as fresh
work), extract the concrete nouns the report is actually about — table/column/class/method
names, not the ticket's own phrasing — and:
1. `grep -ril "<table>.*<column>"` (or the equivalent 2-3 word symbol combination) across
   `jengo-knowledge-private/knowledge/` and `insights/insights.jsonl`.
2. If a hit names a PR number, check that PR's live merge state (`gh pr view` / raw GitHub API
   if `gh auth` is fighting a `GH_TOKEN` override — see
   `jengo-knowledge-private/knowledge/*github-cli-tokens*` for the workaround) and verify the
   fix is an ancestor of the repo's actual default branch, not just "opened" or "reviewed."
3. If confirmed live: this is the ALREADY-SHIPPED shortcut, not a fresh refinement — post one
   reconciliation comment naming both task IDs and the PR, and move the new ticket to whatever
   status matches the resolved sibling (`testing` on JengoWork, since agents can't set
   `done`/`obsolete` there either — same status-gate reasoning as any other duplicate closure).

## Connections
- `refinement-identical-twin-duplicate-tickets.md` — the same-list, same-wording sibling case;
  this doc is the cross-session, different-wording sibling case.
- `duplicate-ticket-unrelated-id-topic-search-body-only-match.md` — also about content match
  beating ID/title match; this case adds "the match target is a specific code symbol, not a
  paraphrased topic."
- `coachingplatform-tenantinit-alter-before-create-1427-pr47-review.md` (this operator's
  MEMORY.md) and `ef-core-ensurecreated-hastables-skip-race-sqlite-alter-before-create.md` — the
  actual root-cause writeup this duplicate re-discovered from scratch.

## Actionable Takeaway
When a review session recommends "file this out-of-scope finding separately," the review
session itself should do a quick symbol-grep against `knowledge/`/`insights.jsonl` for the
concrete table/column/class named in its own finding BEFORE recommending a new ticket — catching
this one hop earlier, at creation time, is cheaper than catching it at refinement time on a
ticket that already exists.

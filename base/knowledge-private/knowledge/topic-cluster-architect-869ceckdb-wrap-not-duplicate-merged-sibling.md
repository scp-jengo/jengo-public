---
title: A fourth duplicate-ticket shape — merged sibling under a non-adjacent task ID, found only via topic-keyword git log grep, resolved by wrapping the existing service rather than diffing for a narrow gap
source: Task 869ceckdb (seo-god, "Topic Cluster Architect") vs sibling 869ck3hzy (PR #264/#445, merged ~4 months earlier), 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [duplicate-ticket, seo-god, wrap-existing-service, git-log-grep, content-cluster]
relevance_to_jengo: Existing duplicate-ticket docs cover identical twins caught pre-refinement, a merged sibling found via gh pr list --search where the fix is a narrow test/coverage gap, and an open sibling resolved by stacking a PR on its branch. This is a fourth shape none of those cover: a merged sibling under a completely unrelated task ID (not adjacent, not same day), found only by grepping git log for the topic's nouns (not gh pr list, not ClickUp comments) — and the correct resolution isn't "find the narrow gap and patch it", it's "wrap the existing service as a dependency and build only the genuinely-new layer on top".
---

# Duplicate ticket resolved by wrapping the existing service, not diffing for a gap

## Core Claim

Sources 1-5e in the standard TODO-dispatch duplicate-check flow (ClickUp comment scan,
`gh pr list --search <taskId>`, topic-keyword PR search, `git worktree list`, phased-roadmap
grep, near-identical-ID grep) mostly assume the duplicate is either (a) still open, (b) close
enough in time/ID to be found by ID-adjacent search, or (c) fully superseded such that the fix
is a narrow gap in an otherwise-complete merged feature. None of those applied here:

- `gh pr list --search "869ceckdb"` (task ID) → empty.
- `gh pr list --state all --search "869ceckdb"` → empty.
- Topic-keyword PR search on open PRs (`cluster`, `topic`) → no hits (the sibling's PR long
  since merged and its branch deleted, so it doesn't show up in an open-PR listing at all).
- What actually surfaced it: `git log --all --oneline -i --grep "cluster"` in the base repo
  clone, which found `90b737d feat: Add AI Content Cluster Builder backend (Task #869ck3hzy)`
  and `17a0200 feat(869ck3hzy): Content Cluster Builder frontend page (#445)` — a task ID with
  **no numeric or textual relationship** to 869ceckdb, merged ~4 months before this task was
  even created.

## Why "diff the merge for a gap" Was the Wrong Frame Here

The existing near-identical-ID doc's resolution pattern is: read the merged sibling's PR,
diff it against a rewrite/regression, ship a small patch for whatever the rewrite broke. That
frame assumes the sibling **fully implements** this task's scope and something later broke a
piece of it. Here that assumption was false: the sibling (`ContentClusterService` +
`ContentClusterController`, task 869ck3hzy) does the GPT-4o pillar+spoke generation and text
export very well, but was never regressed — it simply **never had** three things this task's
spec explicitly asks for, because its own spec (task 869ck3hzy) never asked for them either:

1. **No DB persistence** — `GenerateContentClusterAsync` recomputes and discards; there is no
   `clusterId`, no way to reload a previous run.
2. **No graph visualization** — the `/preview` endpoint already returns `nodes`/`edges` JSON,
   but the frontend (`ContentClusterPage.tsx`) never renders it as a graph, only a flat list.
3. **No real draft creation** — `/export` returns a downloadable JSON/CSV/Markdown string, not
   actual `BlogPost` rows.

Treating this as "diff for the gap" would have meant either (a) wrongly concluding the task
is fully done (grep-clean on "does cluster generation exist" would say yes) or (b) writing a
whole new parallel generation service duplicating ~250 lines of tuned GPT-4o prompts that
already work correctly in production.

## The Resolution Shape: Wrap, Don't Diff, Don't Duplicate

1. Read the sibling's actual service/controller/frontend source in full (not just the PR
   title/commit message) to build an accurate map of what already exists vs. what's missing —
   this task's spec vs. the sibling's actual code, feature-by-feature.
2. Reuse the sibling's generation service as an **injected dependency** (a new
   `TopicClusterService` wraps `ContentClusterService`, calling it for generation and adding
   only the new persistence/export layer) rather than either re-deriving the same GPT-4o
   prompts from scratch or bolting new logic directly onto the old controller (which would
   conflate two ClickUp tasks' ownership of one file).
3. Ship the missing pieces as clean new files (new DB entities + migration, new service, new
   controller at a distinct route, new frontend page/components) that compose with, but don't
   modify, the sibling's existing surface — the old `/content-cluster` page and its "Generate
   Post"-per-article flow stay untouched and both coexist.
4. Document the discovery explicitly in the PR body and ClickUp comment (which sibling task,
   what it already did, what was added) so a future reviewer isn't confused by why a
   "Topic Cluster Architect" PR references a completely differently-numbered task.

## When This Shape Applies vs. the Other Three

| Shape | Sibling status | How found | Fix |
|---|---|---|---|
| Identical twin (`refinement-identical-twin-duplicate-tickets.md`) | Both `backlog`, same body | List scan for identical titles | Close/merge one ticket before refining |
| Near-identical ID (`duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md`) | Merged, ID looks similar | `git log --all --grep <ID>` incidentally matches | Diff merge vs. later regression, patch the narrow gap |
| Todo-stage stacked PR (`todo-stage-duplicate-ticket-stack-pr-on-sibling-branch.md`) | Still **open**, unmerged | Broad topic-keyword PR search | Stack a new PR on the sibling's own open branch |
| **This case** | Merged, **unrelated** ID, branch long deleted | `git log --all --grep <topic-noun>` (not ID, not PR list) | **Wrap** the existing service as a dependency; ship only the genuinely-missing layer as new files |

## Actionable Takeaway

Before concluding "no prior art" on a TODO task whose title strongly implies a well-known
feature category (content clusters, FAQ generation, sitemap builders, etc.), run a
topic-keyword `git log --all --oneline -i --grep` sweep on the base repo **even when**
`gh pr list --search <taskId>` and ClickUp comments are both empty — a fully-merged,
long-ago, differently-numbered sibling leaves zero trace in either of those, only in git
history itself.

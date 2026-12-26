---
title: Two different ClickUp tasks commission the same feature — ship the residual gap, not a full reimplementation
source: JengoWork task 769 (SEO God, "llms.txt Generator for connected sites")
type: pattern
date_integrated: 2026-08-26
tags: [duplicate-work-avoidance, pr-cross-referencing, seo-god, audit-checkers, in-flight-sibling-pr]
relevance_to_jengo: extends the existing family of duplicate-ticket short-circuits (5c-5f in the TODO prompt) to cover the case where the overlap is a genuinely DIFFERENT task, not a rediscovered duplicate of the same ask
---

# Two different ClickUp tasks commission the same feature — ship the residual gap, not a full reimplementation

## Core Claims

1. Two ClickUp tasks can independently commission substantially the same product feature without
   either referencing the other — one narrow and site-specific (task 760: "add llms.txt to
   example.com"), one broad and systemic (task 769: "add an llms.txt feature for connected
   sites, same automation tier as the Sitemap Health Checker"). The narrow one can already have
   shipped a generic, reusable mechanism as an open PR, discoverable only via a topic-keyword `gh
   pr list --search` — the task's own ID search returns nothing.
2. Existing TODO-prompt short-circuits (5c phased-roadmap, 5d near-identical-ID duplicate, 5e
   consolidating-PR regression, 5f cross-board sibling) all assume the overlap is a duplicate of
   the SAME underlying ask, discovered late. None of them cover "genuinely different task, real
   incremental overlap, sibling PR still open/unmerged." The right move isn't listed as a named
   short-circuit but follows the same spirit: don't duplicate, don't block, ship the actual gap.
3. The correct diagnostic is: read what the sibling PR's own body claims ("no physical file
   placement needed on any site running the plugin" — i.e., generic, not site-specific despite
   its task-ID-scoped title), then diff that against the current task's own audit evidence
   (a connected site serves its SPA shell instead of a real llms.txt) to find what neither
   the sibling PR nor any existing checker currently catches.
4. In this case the gap was concrete and small: the existing detection checker
   (`AiCrawlerChecker.CheckLlmsTxtAsync`, task 563) only checked HTTP status, so a 200-status SPA
   catch-all route serving HTML instead of a real llms.txt passed silently. The sibling PR (#715,
   task 760) only builds the generate+deploy half. Task 747's Sitemap Health Checker had already
   solved the identical class of bug (SPA shell served as `/sitemap.xml`) for a different file —
   applying the same content-validation technique to llms.txt was the entire deliverable.

## Key Concepts

- **Generic-mechanism-under-a-narrow-task-ID**: a PR opened to satisfy one specific site/task can
  still be architected as a platform-wide feature (here: shipped inside the SEO God WordPress
  plugin itself, so every site running that plugin gets it, not just the one named in the task
  title). Don't assume a PR's scope is as narrow as its ClickUp task's own title implies — read
  the PR body's own claims about generality.
- **Detection vs. generation+deployment as separable halves**: a "build X" feature request often
  splits cleanly into (a) an audit/checker that flags absence or malformation, and (b) a
  generator/fix path that produces and deploys the artifact. These can ship as independent PRs
  from independent tasks without conflicting, as long as neither touches the other's files.

## Key Relations

- A sibling PR's unmerged status does not block shipping the residual-gap PR — the residual PR
  stands on its own (build clean, tests pass, mergeable independently of the sibling).
- Building the residual-gap PR to avoid touching the sibling PR's exact files (here:
  `wordpress-plugin/seo-god/*`, left untouched) avoids merge-conflict risk between two
  concurrently-open, related-but-independent PRs.
- The ClickUp comment for the residual-gap task should explicitly recommend prioritizing the
  sibling PR's merge, since the two together (not either alone) deliver what the broader task's
  description literally asks for.

## Implications for Jengo

- Before implementing a "build a feature for X" task from scratch, run a topic-keyword PR search
  (not just a task-ID search) even when the task doesn't look like an obvious duplicate — a
  genuinely different, more specific predecessor task may have already built the generic
  mechanism under a PR whose title only names its own task ID.
- When a real, non-overlapping gap is found, ship exactly that gap as its own PR rather than
  either (a) re-implementing the whole feature (duplicate, conflict risk) or (b) treating the
  task as already-satisfied and no-op-closing it (the task's own literal ask — "auto-generates
  and deploys" — genuinely isn't fully delivered by the residual PR alone).
- Route status to `review` normally; the residual PR is independently complete and verifiable
  even though the full feature spans two PRs from two tasks.

## Connections to Existing Knowledge

- Extends `phased-roadmap-comment-merged-phases-never-linked-back-to-clickup.md` (5c) and
  `duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md` (5f) — same family
  of "the real state lives outside this task's own comment thread," but for a same-topic sibling
  task rather than a rediscovered duplicate of the identical ask.
- Related: `stale-comment-claiming-shared-content-locates-missing-wiring.md` — same underlying
  discipline of tracing what a claim ("no fix is offered", "generic feature") actually covers in
  the code before accepting or re-implementing it.

## Actionable Takeaways

- Add a topic-keyword PR search step for any "build/add a feature" task, not only for tasks that
  already look duplicate-shaped.
- When splitting a broad ask into "what's already covered by a sibling PR" vs. "what's the real
  remaining gap," look for an existing, already-proven pattern elsewhere in the codebase for that
  exact class of gap (here: the Sitemap Health Checker's SPA-shell-content-validation pattern) —
  it usually generalizes directly.

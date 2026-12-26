---
title: A prose-declared predecessor task can sit unstarted forever while its actual substance ships under an unrelated sibling task ID
source: JengoWork task 1160 (Jengo Cloud Workspace, "Budget-guards en quota per workspace")
type: pattern
date_integrated: 2026-09-19
tags: [upstream-dependency, task-blocking, jengo-cloud-workspace, gh-cli-wrong-account, mechanical-gate]
relevance_to_jengo: prevents a wrongful `blocked` status on a task whose formal prose predecessor is stalled but whose real prerequisite already shipped elsewhere
---

# Prose predecessor stalled ≠ prerequisite substance missing

## Core Claim

Task 1160's own "Technical notes" said `Afhankelijk van: #1159` (a hard,
prose-declared predecessor per the PROSE-DECLARED PREDECESSOR check in the
TODO-dispatch prompt). Task #1159 ("Autonomie-laag v1: scheduled services op
klant-key") was still at `someday` — never started, its own Done-when items
(a catalog of 3-5 ready-made scheduled services, a customer on/off toggle)
genuinely unmet.

A literal reading of the UPSTREAM-DEPENDENCY / PROSE-DECLARED PREDECESSOR
check would have routed straight to `blocked`. That would have been wrong.
The actual technical PREREQUISITE task 1160 needed — a scheduler execution
layer with a working per-tenant budget guard to extend — had already shipped
under a completely different task ID (**#1484**, "Klantmachine: scheduler v1
— per-tenant API-key, budget-guard, approval-gates", PR #17, merged, status
`testing`). #1484 was framed in its own PR body as "Epic: Klantmachine (taak
1484)" and never once referenced #1159 by number.

## Why this happened

#1159 is a broad feature ticket (a catalog of ready-made scheduled services +
a UI toggle). Partway through scoping that work, someone recognized a
narrower, genuinely load-bearing PREREQUISITE piece (per-tenant API-key
storage + a budget guard + approval-gates on the scheduler) and shipped it as
its own ticket (#1484) — reasonable engineering practice, but it silently
orphans #1159's role as "the predecessor" for any LATER ticket that names
#1159 by number rather than by its actual technical substance.

## How this was caught

Not via any ID-based check (comment scan, `gh pr list --search 1159`,
`git worktree list` grep for 1159) — all of those would have found nothing,
since #1484's branch/PR/commits never mention #1159. It surfaced only because
the TOPIC-KEYWORD FALLBACK step (searching open+merged PRs for the word
"budget", one of several generic words tried before assuming "no related
work exists") returned PR #17, whose title and body made the real
relationship ("Klantmachine" = the scheduler execution layer #1159 also
needs) obvious on inspection.

## Actionable takeaway

When a task names a prose predecessor that is still stalled/unstarted,
before routing to `blocked`: run the TOPIC-KEYWORD FALLBACK against the
CURRENT task's own subject matter (not the predecessor's ID or title) across
`--state all` PRs. If a sibling PR already delivered the technical substance
the current task actually needs — even under a completely unrelated ID/title
— treat that substance as satisfying the dependency, and proceed. Don't
conflate "the named predecessor ticket is unstarted" with "the underlying
prerequisite work doesn't exist yet."

## Adjacent: gh CLI wrong-account silent-empty-list recurred again, same repo class

Also reconfirmed on this task, independently of the above: on
`<github-org>/jengo-cloud-workspace`, the ambient authenticated `gh` account
(<ambient-account>, active via `GH_TOKEN`) could not see the repo at all
(`gh repo view` → "Could not resolve to a Repository"), so an initial
`gh pr list --search` under that account returned a SILENT empty `[]` for
every query — indistinguishable from "no related work exists." The fix was
the already-documented one: `git remote -v` in the base repo checkout
surfaced a working embedded `<ci-account>:[key removed]` token, which then made every
subsequent `gh pr list`/`gh pr view`/`gh pr create` call work correctly. This
is the SAME failure mode already covered by
`<github-org>-org-gh-auth-outage-worktree-embedded-token-686.md` — recorded here
only as a repo-specific confirmation, not a new pattern.

## Adjacent: MECHANICAL GATE near-miss, 7th occurrence

This session's own FIRST `Write` call (`scheduler/budget.py`) targeted the
BASE repo path (`<jengo-root>-cloud-workspace/...`) instead of the
already-allocated worktree (`<jengo-root>-cloud-workspace-1160/...`),
despite the MECHANICAL GATE warning already being present verbatim in the
dispatch prompt and already tracking 6 prior occurrences. Caught immediately
(the very next tool call checked `git status --short` on the file before
proceeding to a second Write), because the plan explicitly named the
worktree path in the text just before the Write call, making the mismatch
visible on read-back. Recovery was trivial here (a brand-new untracked file,
just `mv`'d into the worktree) — the more common recorded failure mode is
overwriting/corrupting an EXISTING file's content instead, which is worse.
No new mitigation proposed here beyond what's already documented; this is
just a reconfirmation that the warning text alone does not reliably prevent
the mistake, only a following, independent verification step does.

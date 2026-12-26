---
title: Security-audit follow-up tickets are pre-audited and arrive as a cross-referencing batch
source: Task 869ecnnyc refinement session, 2026-08-01
type: pattern
date_integrated: 2026-08-01
tags: [clickup-refinement, security, a client-insights, audit]
relevance_to_jengo: Jengo's refinement skill (clickup-refinement.md) didn't yet have a documented pattern for tickets that are the direct output of a formal security audit rather than an ad-hoc bug report.
---

# Security-audit follow-up tickets are pre-audited and arrive as a cross-referencing batch

## Core Claims

1. A security audit (a client Insights, task 869eckpa0, PR #794) produced ONE PR containing only a findings report (`docs/audits/869eckpa0-security-audit/FINDING.md`) — no code changes — and filed one ClickUp follow-up task per Critical/High finding, all in the same list, all named `[SECURITY-...] <symptom>`.
2. Each follow-up ticket's body IS the audit's own finding writeup (affected files, finding, failure scenario, recommended fix) — this already satisfies pitfall #6's "audit-quality ticket" bar (≥2 file:line citations + a specific claim). Delegating an Explore sub-agent to rediscover what the audit already found is wasted work; verify the cited claims directly via `git show origin/<branch>:<path>` instead.
3. The audit report itself names which OTHER follow-up tasks are related/chained (an "Impact" line can say that one finding chains into another finding). Reading the full FINDING.md (fetch the PR's head commit, `git show <headRefOid>:docs/audits/.../FINDING.md`) surfaces this cross-referencing for free — cite the sibling task IDs in Technical notes as "related, not blocking" rather than rediscovering the relationship independently or missing it.
4. The audit PR being open and unmerged does NOT mean the follow-up tickets are blocked on it — the PR only adds documentation, so there's nothing to merge before implementation can start on any follow-up.

## Key Concepts

- **Audit-batch ticket:** a backlog ticket whose entire content is a pre-diagnosed, file:line-cited finding from a completed security/quality audit, as opposed to a symptom report a human noticed.
- **Documentation-only audit PR:** distinguishable via `gh pr view N --json files` — if every changed file is under `docs/` (or similarly non-runtime), there's no fix to gate on, only a report to cross-reference.

## Implications for Jengo

- When a refinement task's body cites `docs/audits/<id>-security-audit/FINDING.md` + a PR number, treat this as a strong "skip Explore, verify directly" signal (extends pitfall #6), and additionally: (a) confirm the audit PR's file list is documentation-only before assuming it's a code predecessor, (b) pull the full FINDING.md via `git show <headRefOid>:<path>` to read the specific finding's cross-references to sibling ClickUp IDs, since those sibling IDs are usually NOT restated in the individual ticket bodies themselves — only in the umbrella report's "Follow-up tasks" table.
- Same discipline applies to any future audit-batch this repo (or another project) produces: check the audit report for a "Follow-up tasks" table before assuming a security ticket exists in isolation.

## Connections to Existing Knowledge

- Extends pitfall #6 (audit-quality ticket, skip Explore) and pitfall #185-style "check what a same-batch sibling already resolved" reasoning in `skills/clickup-refinement.md`.
- Related, narrower finding: [[a client-insights-markdown-render-sanitization-decision-superseded]] — this specific ticket (H3 in the audit) is the resolution of a sanitization question a prior, unrelated refinement pass (pitfall #33) had explicitly declined to decide unilaterally.

## Actionable Takeaways

- On any future a client Insights (or other project) security-audit-batch ticket: fetch the audit PR's FINDING.md once, extract the full "Follow-up tasks" table, and reuse it for every sibling ticket refined this session or later — cheaper than re-deriving relationships per ticket.

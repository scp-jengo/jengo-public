---
title: Judging a skill-pitfall experiment for a rare task class - count the class in agent logs, separate authored text from echoed text
source: JengoWork task 5867 (experiment-gate verdict for 2026-09-30-refinement-pitfall-227-security-scan-ledger-and-token-probe), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, refinement-skill, security-scan, agent-logs]
relevance_to_jengo: a pitfall added to clickup-refinement.md targets one task class; the verdict needs the sessions of that class after the commit, and a grep for the forbidden phrase is mostly noise.
---

# Judging pitfall 227 (security-scan ledger criterion + leaked-token probe)

1. **Class = backlog logs whose header has `Task: [Security] ...` and `Type: ClickUpTask_BACKLOG`** (IAM security-scan intake). 66 such logs 2026-10-05..19, all after the pitfall commit d3179b2 (2026-09-30). Baseline: 3 recurrences of the "mark finding resolved in .jengo/security-findings.json" criterion before it (Lango 4619/4625, then 4642).
2. **A phrase grep over whole logs is noise:** the forbidden phrase appears in tool RESULTS (the skill text read via grep, harness-evolution log, the scanner's own task body "recorded in .jengo/security-findings.json"). Restrict to `tool_use` lines (what the agent authored) and then read the context: 0 authored ledger criteria in 66 sessions; the sessions that hit it read pitfall 227 first.
3. **Second half unobserved:** no post-commit session met a leaked ClickUp `pk_` token, so the token-probe half has no exposure. Verdict `worked` for the ledger half only; say so.
4. Logs only exist from 2026-10-05 here, so 09-30..10-05 is blind.

Related: `experiment-gate-watchdog-prompt-verdict-golive-is-first-selfdeploy-exposures-in-agent-logs-n1-5869.md`, `security-scan-leaked-clickup-token-already-revoked-probe-first-ledger-ac-unimplementable-4642.md`.

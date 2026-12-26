---
title: Recurring meta-pattern audit task needs splitting by ownership boundary, not one PR
source: SEO God task 960 (PR #757), predecessor task 943
type: pattern
date_integrated: 2026-08-30
tags: [task-scoping, recurring-audit, ownership-boundary, taskmanager, seo-god, regression-tracking]
relevance_to_jengo: SEO God runs a recurring self-audit that periodically files "meta" tasks
  describing gaps in the development/orchestration PROCESS itself (not a bug in SEO God's own
  product code). Those tasks live on the project's own board by construction (that's where the
  audit runs), which makes it easy to try to fix them entirely within that project — even when
  the actual fix belongs to a different, shared system.
---

# Recurring meta-pattern audit task needs splitting by ownership boundary

## Core Claims

1. A task that reads as "project X keeps hitting problem Y" can actually be two different asks
   bundled together: one genuinely scoped to project X, and one that's about a SHARED system
   every project depends on (here: the task manager's own closure/status rules).
2. The signal that a task needs this split: its proposed fix, if implemented literally, would
   require write access to a system the originating project doesn't own or can't reasonably
   duplicate per-project.
3. Implementing the whole thing inside the originating project's repo produces a narrower,
   weaker fix than the task actually asked for, and duplicates logic that — if built once in the
   owning system — would benefit every project, not just this one.

## Key Concepts

- **Recurring meta-pattern task**: a task filed BY a recurring process (here: SEO God's
  self-audit) ABOUT that process itself — e.g. "the WAF-block finding keeps getting closed
  without the fix holding, 12+ times." Distinct from an ordinary bug report about the product
  under audit.
- **Ownership boundary**: which repo/system actually enforces the behavior in question. Task
  closure (`PUT status=done/closed`) is enforced by the task manager's own `LaneKind` gate, not
  by any individual project's code — so a fix that needs to intercept closure belongs there, not
  in the project that happened to file the complaining task.

## Key Relations

- SEO God task 913 (PR #755) added detection: RegressionCount/IsChronicRegression tracking +
  an internal Slack/email alert when a previously-fixed audit finding regresses again.
- SEO God task 943 (needs-input, design-choice gate: paste-back vs. auto-create) proposed
  linking an audit finding to its externally-filed tracker task, so a regression could reopen
  that task specifically, not just alert internally.
- SEO God task 960 re-filed the whole meta-pattern with more evidence (WAF-block finding closed
  12+ times) and added TWO asks task 943 didn't cover: (a) a regression counter visible in the
  UI escalating to "mandatory human review" at 3+ regressions, and (b) silently re-verifying the
  underlying check BEFORE allowing closure in the first place, not just catching it after the
  fact on the next audit run.
- Ask (a) is SEO-God-scoped (the audit pipeline already runs there) — implemented directly in
  PR #757: `RegressionTrackerOptions.MandatoryReviewThreshold` (default 3) routes a reopen to a
  human-only lane (`needs input`) with urgent priority instead of the normal agent-workable lane,
  once a check has regressed 3+ times.
- Ask (b) is task-manager-scoped: closure of ANY project's task is gated by the task manager's
  own status rules, and pre-closure verification would need to live there to cover every
  project, not just SEO God. Implementing it inside SEO God's FixVerificationService would only
  ever catch a regression on the NEXT full site audit (hours to days later), never prevent the
  premature closure itself, and would need to be re-invented per-project anyway.

## Architecture / Mechanism

Split protocol applied this session:
1. Read the proposed fix literally and ask: "what system would actually need to change to
   deliver this, end to end?"
2. If the answer spans more than the originating project — implement the project-scoped slice
   in the originating project's PR, and file a SEPARATE, well-scoped follow-up task on the board
   for the system that actually owns the rest. Cross-reference both directions (the follow-up
   names the originating task; the originating PR/comment names the follow-up task ID).
3. Don't silently drop the un-owned half as "out of scope" prose in a PR description — that's
   exactly the "DEFERRED-SCOPE FOLLOW-UP MUST BE FILED, NOT JUST PROMISED" failure mode this
   same orchestration prompt already warns about, just at project-boundary scale instead of
   PR scope.

Board discovery for the split: `GET /space/{spaceId}/folder` lists every list/board with a
human-readable name (`Jengo AGI`, `TaskManager`, `SEO God`, ...) — cheaper and more reliable than
guessing a board ID from a repo name.

## Implications for Jengo

- Any recurring audit/monitoring process (SEO God's technical audit, a future equivalent on
  another project) can surface this same shape of task: "the process that manages MY work keeps
  failing me" — worth explicitly checking whether the fix belongs in the audited project or in
  the process/system doing the managing (task manager, orchestrator) before implementing.
- A design-choice gate on a PREDECESSOR task (943's paste-back-vs-auto-create question) can be
  resolved as part of implementing a SUCCESSOR task that subsumes it (960) — apply the same
  DESIGN-DECISION GATE WITH A REVERSIBLE DEFAULT logic (already documented) across task
  boundaries, not just within one task's own re-queue history. Update the predecessor task's
  status/comment too, don't leave it stranded at `needs input` once its question is answered
  elsewhere.

## Connections to Existing Knowledge

- [[jengowork-task-put-description-utf8-mojibake-task397]] — same task-manager comment/description
  API, unrelated failure mode (mojibake vs. this session's own bash-backtick-in-python-heredoc
  corruption, a related but distinct gotcha: unquoted backticks inside a Bash `python -c "..."`
  double-quoted string get interpreted as command substitution BEFORE python ever sees them —
  fix is a real heredoc/Write-authored file, not just avoiding curly quotes).
- Precedent for the general split pattern: `stalled-design-decision-gate-resolve-with-documented-default-749.md`.

## Actionable Takeaways

- When a recurring-audit-generated task's proposed fix requires capability outside the
  originating project's own repo, split it explicitly at that boundary rather than either (a)
  attempting the whole thing in the wrong repo, producing a weaker duplicate, or (b) shipping
  only the in-scope half with the rest silently dropped from the PR description.
- Bash: never place literal backticks inside a double-quoted `python -c "..."` argument — Bash
  resolves them as command substitution before Python parses the string, silently deleting
  their contents. Use a heredoc or a Write-tool-authored file for any generated text containing
  backticks (status names in prose, code-style quoting, etc.).

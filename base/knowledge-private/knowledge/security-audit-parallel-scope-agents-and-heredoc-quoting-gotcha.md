---
title: Multi-area security audit tasks — parallel per-scope research agents, mandatory spot-checks, and a bash heredoc quoting gotcha
source: ClickUp TODO task 869eckpa0 (a client Insights, 2026-08-01)
type: pattern
date_integrated: 2026-08-01
tags: [security-audit, subagent-orchestration, clickup, bash, heredoc, quoting]
relevance_to_jengo: Reusable for any future "audit the whole application" style TODO task (security, accessibility, performance, code-quality) that spans multiple large, independently-scoped codebases/directories.
---

# Multi-area security audit execution pattern

## Core Claims

1. When a TODO task asks for a full security (or similar) audit across N large, independently-scoped areas (here: backend API ~421 files, admin frontend ~117 files, WordPress plugin/theme ~55 files, public SPA ~16 files), the efficient approach in a headless orchestration session is to dispatch one **foreground** `Agent` call per scope area, all in a single message so they run in parallel — never `run_in_background:true` for this (see the session's standing headless-mode warning: a backgrounded core-work agent gets the parent session killed by the ~600s wait ceiling with nothing to show for it). Each agent gets a self-contained prompt naming: the exact directory/file-count scope, the project's own security baseline doc to read first, a numbered checklist of concrete things to grep/check (auth attributes, raw SQL, hardcoded secrets, CORS, nonce/capability checks for WordPress, etc.), and an explicit instruction to report severity + file:line + concrete failure scenario + fix for every finding, AND to report what was checked and found FINE (so severities in the final synthesis are justified both ways).
2. Sub-agent findings must not be trusted at face value before they're used to file tickets or ship a report. After the 4 parallel agents returned ~29 total findings, the 4-5 most severe (Critical) claims were independently re-verified with a direct `grep`/`Read` against the actual worktree source before being written into the final report or turned into ClickUp tasks. All 5 held up exactly as described — but this step is what makes the report trustworthy rather than a repackaging of an agent's unverified prose, and it directly satisfies this task class's own "How to test: spot-check 2-3 findings against the actual code" requirement.
3. **Bash heredoc quoting gotcha (this session's environment):** writing a large multi-line Python (or any) script via `cat > file << 'EOF' ... EOF` through the Bash tool broke with `unexpected EOF while looking for matching \`''` as soon as the heredoc body contained certain quote-heavy text (e.g. a description string with `'a client-setup-2026'` wrapped in single quotes). The heredoc delimiter itself was correctly quoted (`'EOF'`, preventing `$`/backtick expansion), so this is not the standard heredoc-in-YAML class of bug (`[[github-actions-flush-left-heredoc-breaks-yaml-block-scalar]]`) — it points at the Bash tool's own invocation wrapping the whole multi-line command in a way sensitive to embedded single quotes anywhere in the payload, not just at the heredoc boundary. Root cause not fully isolated this session (not worth the detour mid-task), but the reliable workaround is to **skip the Bash heredoc entirely for any sizeable text/code payload and use the `Write` tool to create the file directly**, then `Bash`/`PowerShell` only to *execute* it (`python file.py`). This avoided the issue completely on retry.

## Implications for Jengo

- For any future "audit the whole app" TODO task, default to: (a) draft PR opened immediately with a stub `FINDING.md` per the repo's existing `docs/audits/<task-id>-<slug>/` convention, (b) N parallel foreground research agents (one per named scope area from the task's Technical notes), (c) manual spot-check of every Critical finding before writing the synthesized report, (d) file one follow-up ClickUp task per Critical/High finding (not Medium/Low/Info — keeps follow-up volume reviewable), each with enough file:line + fix detail to be independently actionable, linked back from the report and vice versa.
- When a task body (ClickUp description, code comment, generated content) needs to contain literal single quotes and is being authored via a shell tool, prefer `Write` over a Bash/PowerShell heredoc. This generalizes beyond ClickUp task creation — any Python/JS one-off script with realistic prose (which tends to contain apostrophes/quoted terms) is safer written with `Write` first, run second.

## Connections to Existing Knowledge

- `[[a client-platform-docs-audits-convention-and-whole-app-scope]]` — the refinement-phase scoping this task's implementation followed exactly.
- `[[github-actions-flush-left-heredoc-breaks-yaml-block-scalar]]` — a different heredoc pitfall (YAML block-scalar indentation), noted here only to distinguish it from this session's bash-quoting issue; don't conflate the two.
- `[[aspnetcore-class-plus-method-authorize-attributes-and-not-or]]` — this audit specifically re-checked for that exact pattern across the current controller set and found no live instance of it (worth noting as a negative result: the prior fix wave appears to have fully closed that class of bug).

## Actionable Takeaways

- Task 869eckpa0 shipped as PR #794 (docs-only): 5 Critical, 6 High, 6 Medium, 7 Low, 5 Info findings across all 4 scoped areas. All 5 Critical + 6 High findings filed as individual follow-up ClickUp tasks (869ecnny1/3/4/6/8, 869ecnnya/b/c/d/e/g) in the same list, cross-linked both directions.
- Findings with a production blast radius (a hardcoded signing-secret fallback that matched the production config, an auth hook that was broader than its intended routes) were flagged to the owner directly and handled through the follow-up tickets rather than described in the report body; generic lesson: escalate critical audit findings out-of-band the moment they are verified.

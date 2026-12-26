---
type: pattern
confidence: 0.95
source: session-2026-07-14
trigger: "the owner: task 869e48cr0 was an unreadable mess for humans — generalize a fix into the system"
tier_origin: private
created: 2026-07-14
status: active
---

# Human-Readable ClickUp Output (v2) — rule, rationale, implementation map

## The rule

Everything an agent writes to ClickUp is written **for the human scanning the task**, not for the next agent. A teammate must be able to: scan title + description → know what must be done; scan comments → know what happened and what's next.

- **Descriptions (Definition of Ready, v2):** `Problem` → `Solution` (functional — what the user can do/see, zero file paths) → `Done when` (observable behavior checkboxes) → `How to test` (page, action, expectation) → `How to review` (what the reviewer checks) → `Technical notes` (last, brief, optional). 600–1500 chars. Title = grammatical imperative sentence.
- **Comments:** ≤5 short lines (cap 10): what happened → result in plain English (conclusions, never verification transcripts) → what's next and who owns it. Detail belongs in the PR. Exception: CHANGES REQUESTED may list file:line issues after a plain-language summary.

Worked example: task 869e48cr0 (before: broken-English title + 2400-char file:line wall + transcript comments; after: v2 format, comments edited in place).

## Why

The v1 refinement format optimized for "implementation-ready without further questions" and produced descriptions only an agent could love. But the executing agent re-analyzes the codebase anyway (Phase 2 always runs), so the file:line wall bought nothing — while humans (the people who test, review, and pay for the work) couldn't tell what a task was about. Writing for the human costs the agent nothing and is what the task board is *for*.

## Implementation map (all live since 2026-07-14)

| Surface | Change |
|---|---|
| `jengo-agi/Services/AgentCoordinator.cs` | Shared `ClickUpHumanStyle` const injected into todo/review/backlog/watchdog prompt builders; backlog prompt carries the v2 DoR (PR #15, merged to develop, deployed to dev) |
| `jengo-agi/Services/CyclingResolverService.cs` | Resolver default prompt: brief comments; vague-task rewrites use v2 format |
| `jengo-system-private/skills/clickup-refinement.md` | v2 (this repo) — v1 budget tables retired, all verification pitfalls intact |
| `jengo-system-machine/.claude/skills/{clickhub-coding-agent,clickup-reviewer}/SKILL.md` | Comment guidelines aligned to the 3-line shape |

## Operational lessons captured with it

1. **Dashboard prompt overrides mask code defaults.** `prompts.json` on the deployed server overrides the hardcoded prompt builders per type. On every prompt-changing deploy, check the server's `prompts.json` — an old saved override silently wins. (2026-07-14: it was `{}`, defaults active.)
2. **jengo-system-private branch unification.** main and master had silently diverged since 2026-07-10 (server agents pushed learning to master; local pushed to main). Merged master→main at `78b8ee1`, dev-server clone switched to main. Follow-up tasks: 869e4txk2 (retire master), 869e4txjz (committed vault key found on the master lineage — rotate + remove).
3. **ClickUp comments by the same API user are editable in place** via `PUT /api/v2/comment/{comment_id}` — prefer editing your own noisy comment over posting a second one.

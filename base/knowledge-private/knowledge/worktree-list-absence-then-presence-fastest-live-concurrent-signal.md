---
title: A worktree absent in one `git worktree list` call and present in the next is the fastest live-concurrent-session signal
source: Task 869en7z5c (a client Insights) — footer BCC-band/stats block frozen at initial-load language across soft-nav
type: pattern
date_integrated: 2026-08-21
tags: [worktree, concurrency, orchestration, clickup, race-detection]
relevance_to_jengo: refines the existing LIVE-VS-STALE CHECK protocol used before every worktree allocation
---

# Worktree absence-then-presence across two list calls is a faster live-concurrency signal than diff-growth

## Core Claims
1. `git worktree list` run twice within the same session, minutes apart, with a target-task worktree missing the first time and present (with real uncommitted diffs) the second time, is direct proof of a concurrent session — no repeated diffing needed to establish it.
2. This is faster and higher-confidence than the previously documented pattern (`knowledge/live-concurrent-worktree-detection-via-repeated-diff-growth.md`), which requires several diff-hash checks over minutes to distinguish a live session from a stalled/abandoned one, because a worktree that didn't exist moments ago cannot be a stale leftover by definition.
3. Once a live session is confirmed this way, a short bounded poll loop (`while` + `sleep`, checking `git rev-parse HEAD` for a new commit) is enough to detect completion — no need to guess whether to adopt-as-abandoned or back off, since the answer ("wait, don't write") is already established.
4. On task 869en7z5c, the concurrent session went from mid-implementation (3 files + 1 new test file, all matching the intended fix almost line-for-line) to fully committed + pushed + PR opened + ClickUp comment posted + status moved to `review`, inside a ~4-minute poll window — the whole remaining lifecycle can complete faster than a cautious observer's own investigation phase.

## Key Concepts
- **Worktree pool churn**: on this host, `git worktree add`/removal happens fast enough (seconds to low minutes) that a `git worktree list` snapshot at session start cannot be trusted as durable — re-running it later in the same session is cheap and can reveal new arrivals.
- **Prunable worktree**: `git worktree list` marks a worktree `prunable` once its directory is gone but the git metadata hasn't been cleaned up yet — this is the signal a sibling session finished its own `Feature Development Mode` lifecycle (worktree → PR → release worktree) correctly.

## Implications for Jengo
When step 4/4b/4c's `git worktree list` check comes back empty at the START of a TODO dispatch, that is NOT a durable "no prior work" result for the rest of the session — a second, later `git worktree list` call (e.g. right before allocating a worktree, or opportunistically after other read-only investigation) can catch a sibling session that started only slightly after this one. Treat any newly-appeared task-ID-matching worktree as live-by-construction; skip the repeated-diff-hash stability check entirely and go straight to a bounded completion poll.

## Connections to Existing Knowledge
- [[live-concurrent-worktree-detection-via-repeated-diff-growth]] — the diff-growth variant for an ALREADY-PRESENT worktree; this doc covers the faster ABSENT-then-PRESENT variant.
- [[watchdog-live-concurrent-session-detection-before-worktree-edit]] — general principle of not writing to a worktree that might be live.
- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] — what to do once the sibling's PR is open: independently verify rather than re-implement.

## Actionable Takeaways
- Re-run `git worktree list` immediately before the MECHANICAL GATE's first Edit/Write call, not only during Step 0 — it's a near-zero-cost check that can catch a sibling session that started after this session's own Step 0.
- If a worktree appears between two checks, do not touch it. Poll (bounded, e.g. 12×20s) for a new commit on its branch, then independently verify (build + test) rather than re-implementing — this closed task 869en7z5c with zero duplicate work and zero wasted implementation tokens.

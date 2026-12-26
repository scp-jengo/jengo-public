---
title: Staging only your own files does not prevent a concurrent git add -A from riding into your commit
source: Task 402 (JengoWork board 6) session, 2026-08-13 (jengo-knowledge-private)
type: discovery
date_integrated: 2026-08-13
tags: [git-safety, shared-repo, concurrency, insights-jsonl]
relevance_to_jengo: closes a dangling cross-reference from shared-repo-append-races-concurrent-full-file-rewrite.md, which named this doc but it was never written
---

# Staging only your own files does not prevent a concurrent git add -A from riding into your commit

## Core Claims

1. The standing discipline for shared, non-worktree-isolated repos (`jengo-knowledge-private`, `jengo-system-private`, `jengo-identity-private`, `jengo-registry-machine`) is "stage only the exact paths you changed, never `git add -A`." That protects against pulling in a sibling session's *untracked/unrelated* files.
2. It does NOT protect against a sibling session violating the same rule. If a concurrent session runs `git add -A` (or `git add` on a file you also independently modified) in the narrow window between your own `git add <files>` and your `git commit`, their staged changes ride into your commit — even though you never staged their file yourself.
3. This is silent: `git add`, `git commit`, and `git push` all report success. The only tell is `git show --stat HEAD` listing a file you didn't intend to touch, or a per-file insertion count larger than your own edit.

## Architecture / Mechanism

Observed 2026-08-13, task 402 (JengoWork board 6 backlog refinement) concurrent with another live session working sibling task 405 on the same board:

1. Session A (this one) appended one line to `insights/insights.jsonl` and one entry to `logs/reflection.log.md`, then ran `git add insights/insights.jsonl knowledge/<own-file>.md logs/reflection.log.md` (three named paths only) and committed successfully — clean commit, correct content.
2. Minutes later, Session A made a small follow-up edit to the same knowledge doc and ran `git add knowledge/<own-file>.md` (one named path). In between the earlier commit and this `git add`, Session B (task 405) had appended its own line to `insights/insights.jsonl` and reflection.log.md and had a `git add -A`/broad-add in flight.
3. Session A's `git commit` landed with **two files staged**, not one: `insights/insights.jsonl` (Session B's line) rode in alongside the intended knowledge-doc edit. `git status --short` right before the commit showed `insights.jsonl` as unstaged (leading space, " M") — correct at that instant — but Session B's own add operation staged it before Session A's commit actually executed, a pure timing race invisible to any single status check.
4. No content was lost or corrupted — Session B's line was real, correctly authored, and would have been committed by them anyway. The only defect is attribution/provenance: it landed under Session A's commit message instead of Session B's, and Session A's `git diff --cached --stat` immediately before commit (if run) would have caught it.
5. `logs/reflection.log.md` showed the mirror case in the same session: 2 lines appeared staged-but-not-yet-committed that Session A never staged, then a moment later `git log` showed Session B had committed them independently (`9f86a71e`) — the race resolved itself benignly because Session B completed its own commit before Session A touched that file again.

## Implications for Jengo

- Naming exact paths in `git add` is necessary but not sufficient in these shared clones — it prevents you from *choosing* to sweep in unrelated files, but a concurrent session's own `git add -A` (a rule violation on their part) can still staple their staged content onto your next commit regardless of what you named.
- Before every `git commit` here, run `git diff --cached --stat` (per the sibling doc's existing rule) — for THIS failure mode specifically, check that every file listed is one you actually intended to touch, not just that line counts look plausible. A file you never `git add`-ed appearing in the cached diff is the tell.
- If it happens and the absorbed content is legitimate (as here): no recovery action needed, just note it — don't revert or amend (amending risks conflicting with the other session's own commit if they haven't committed yet). If the absorbed content looks wrong/unfinished, do not commit — unstage just that path (`git restore --staged <path>`) and let the owning session handle its own commit.

## Connections to Existing Knowledge

- `knowledge/shared-repo-append-races-concurrent-full-file-rewrite.md` — names this doc as the "staging absorption" sibling to its "content truncation" finding; this doc fills that previously-dangling reference.
- `knowledge/concurrent-worktree-dispatch-detection.md` — same shared-clone root cause, different failure mode.

## Actionable Takeaways

- `git diff --cached --stat` before every commit in these four repos, checked against "did I intend to touch every listed file," not just line-count plausibility.
- A benign absorption of a concurrent session's real, well-formed content needs no fix — only a corrupted/incomplete absorption does.

---
title: Stacked PR on an already-merged predecessor shows a stale cumulative diff in gh pr diff — and a concurrent merge can still leave a real AC gap unaddressed
source: JengoWork task 657 (jengo-agi, board 1) review session, 2026-08-23
type: pattern
date_integrated: 2026-08-23
tags: [code-review, stacked-pr, gh-pr-diff, concurrent-merge, acceptance-criteria, jengo-agi]
relevance_to_jengo: Jengo runs the review flow on stacked-PR chains constantly (phased A1/A2/A3-style tasks are the norm on jengo-agi, a client-platform, etc). This is a new, previously undocumented failure mode in that flow.
---

# Stacked PR on a merged predecessor: stale `gh pr diff`, plus a concurrent-merge race that still needs its own gap check

## Core Claims

1. When PR B is stacked on PR A's branch, and PR A already merged to develop (via squash, so PR A's original commit SHA never becomes an ancestor of develop — only its squashed content does), `gh pr diff <B>` and the GitHub UI's "Files changed" tab can keep showing PR A's ENTIRE content as part of PR B's diff, even though it is already live on develop. This happens specifically when PR B's branch is `diverged`/`CONFLICTING` against develop (`gh api .../compare/develop...<branch>` reports nonzero `ahead_by` AND `behind_by`) — GitHub's diff view falls back to a stale merge-base rather than recomputing against current develop.
2. The fix is mechanical: merge/rebase develop into the PR's branch locally (not just read `gh pr diff`), then run `git diff origin/develop...HEAD -- <touched files>` — a 3-dot diff computes off content at the merge-base, so once PR A's content is genuinely identical between the branch and develop, it drops out of the diff entirely, leaving only PR B's true incremental contribution. This shrank a "459 additions" `gh pr diff` down to a real ~135-line diff in this case.
3. Reviewing the STALE cumulative diff risks either double-reviewing already-shipped work, or missing that a whole explicit acceptance-criteria bullet was never implemented — because the noise from the already-merged predecessor's file additions can bury (or in this case, simply outlast the review time available before) a clean read of what's actually new.
4. Separately, and compounding the above: while resolving this locally (a genuinely multi-minute operation — merge, rebuild, diff), a CONCURRENT session merged the same PR (rebuilt as its own cherry-pick onto current develop, per its own commit message) and moved the task straight to `testing`. This is the documented RE-CHECK LIVE STATE FIRST race (see `concurrent-worktree-dispatch-detection.md`), but the general guidance ("if your own findings are consistent, exit silently; if not, post ONE comment + open a follow-up task") needed to be exercised for a real, still-live gap: the concurrently-merged code was missing one of the task's three explicit top-level bullets (SignalR live-updates via the existing DashboardBroadcaster pattern) entirely — not a subtle judgment call, a named requirement with zero attempt.
5. The concurrent merge is not itself evidence the gap review is moot. A sibling session merging fast (because its own diff read looked complete, likely because it read the SAME either-stale-or-not-yet-locally-corrected diff) says nothing about whether the merged code actually satisfies every acceptance-criteria bullet.

## Key Concepts

- **Stale cumulative diff**: `gh pr diff`/GitHub's diff view is not guaranteed to reflect `<current-default-branch>...<PR-head>` when the branch has diverged (both ahead and behind) — it can reflect an older merge-base from before the divergence, showing already-merged content as "new" in the PR.
- **True incremental diff via local merge**: merging the base branch into the PR branch locally, then diffing with `origin/<base>...HEAD` (3-dot, content-based, not commit-identity-based) is what actually isolates the PR's own contribution once its predecessor's content is provably identical to develop.
- **Concurrent-merge race with a real finding**: the standard guidance is "exit silently if consistent" — this is the confirmed shape of the "NOT consistent" branch: an explicitly-named AC bullet with literally zero implementation attempt (not a subtle edge case), found only because local diff correction surfaced the true (smaller) scope of the change, which made the missing SignalR wiring obvious by its complete absence rather than being buried in noise.

## Architecture / Mechanism

Task 657 ("A2: Nodes-dashboard tab + node control API") built on task 651 ("A1: node registry"), PR #106 (A1) already merged. PR #107 (A2) was opened from a branch that still contained A1's own commit (`62c53af1`) plus A2's own commit (`64d98dd1`), stacked directly on top rather than rebased after A1 merged. `gh api .../compare/develop...feat/nodes-dashboard` reported `{"ahead_by":2,"behind_by":4,"status":"diverged"}` — mergeable was `CONFLICTING`. `gh pr diff 107` showed 538 lines including a full "new file" `NodeRegistryService.cs` (278 lines) that was already live on develop since PR #106. Merging develop into the branch locally (clean, no conflicts — squash-merged content matched byte-for-byte) and re-diffing with `git diff origin/develop...HEAD -- Program.cs Services/NodeRegistryService.cs wwwroot/index.html` cut this down to the true 128-line incremental diff, which is what actually needed review.

That true diff was well-implemented and cleanly built — but a targeted grep for `DashboardBroadcaster`/SignalR usage (required by the task's own third bullet: "SignalR-updates voor live nodestatus, bestaand DashboardBroadcaster-patroon") came up completely empty in both the service layer and the frontend (`grep -n "connection.on\|hub.on" wwwroot/index.html` showed only the pre-existing StatusUpdate/AgentEvent/AgentLog handlers, nothing node-related; no `setInterval(loadNodes, ...)` either — nodes only ever load on tab-open or manual Refresh click). By the time this was confirmed, `gh pr view 107` showed `state: MERGED`, `mergedAt` seconds earlier, merged by the same bot account that had opened it (a concurrent orchestration session's own merge). The task was already at `testing`.

## Implications for Jengo

1. For any stacked-PR review where `gh api .../compare/<base>...<head>` reports `status: diverged` (not just `behind`), do the local merge BEFORE trusting `gh pr diff`'s line count or file list to scope the review. A `diverged` status is the tell that the diff view may be stale, not just conflicting.
2. Finding a real gap late (after a concurrent merge) does not mean the finding is moot. Follow the existing RE-CHECK LIVE STATE FIRST guidance literally: verify the gap is still present on current develop (re-fetch the merged files via `gh api .../contents/<path>?ref=develop`), then post one comment + file a dedicated follow-up task — do not revert the merge, do not move status backward.
3. This reinforces (does not replace) the existing BULLET-TAG-VS-FULL-SPEC and MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED checks in the review protocol: an explicit top-level requirement bullet can be entirely unimplemented in an otherwise clean, well-tested PR, and the way to catch it is a targeted grep for the specific mechanism the bullet names (here: the literal class name `DashboardBroadcaster`), not just reading the diff for "does this look complete."

## Connections to Existing Knowledge

- [[concurrent-worktree-dispatch-detection]] — the general concurrent-merge race guard this session's second half is a confirmed instance of.
- [[stacked-pr-base-deleted-auto-close-recovery]] — a different failure mode on the same "stacked PR on a task chain" shape (branch deletion auto-closing a sibling PR), not the stale-diff issue documented here.
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — this repo's own established verification pattern (isolated Kestrel harness); the missing SignalR wiring is a build-time/code-completeness gap, not something an isolated harness would have caught either, since nothing in the harness exercised the DashboardBroadcaster path at all.

## Actionable Takeaways

- Before scoping a stacked-PR review off `gh pr diff`'s line/file count, check `gh api repos/<owner>/<repo>/compare/<base>...<head>` for `diverged` status; if diverged, merge locally and re-diff with `git diff origin/<base>...HEAD -- <files>` to get the true incremental scope.
- Grep for the literal mechanism named in any task bullet ("bestaand X-patroon", "reuse Y") rather than trusting that a clean, well-tested diff implies every named requirement was attempted — absence of the named class/function anywhere in the diff is a fast, cheap, definitive check.
- On a confirmed concurrent merge with a real remaining gap: verify against current develop, comment once, file a follow-up task, leave status alone. Never re-open/revert to chase a gap that a human-visible testing pass will likely also catch.

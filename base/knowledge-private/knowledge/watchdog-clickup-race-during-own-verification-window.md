---
title: Watchdog ClickUp race during its own verification window
source: task 869edf3na (WhatsApp Bridge, deploy pipeline hardening, 2026-08-04)
type: discovery
date_integrated: 2026-08-04
tags: [watchdog, clickup, concurrency, orchestration, duplicate-comment]
relevance_to_jengo: closes a gap in the watchdog protocol's concurrent-session guard
---

# Watchdog ClickUp race during its own verification window

## Core Claims

1. STEP 1.6b's live-concurrent-session guard (poll `git status`/`git log` before touching a
   worktree) only protects the *start* of a watchdog session. It does nothing for the several
   minutes a watchdog then spends independently verifying (`gh pr view`, code greps, re-running
   local gates) — a concurrent todo/review dispatch on the exact same task can finish and post
   its own confirmation comment inside that window.
2. Because the watchdog's only comment-history read happens in STEP 1 (start of session), it has
   no way to detect a sibling session's comment that lands *after* STEP 1 but *before* the
   watchdog's own STEP 5 POST — so it proceeds to post a redundant confirmation.
3. This is a distinct race window from the two already documented: STEP 1.6b (worktree edits
   racing a live implementer) and the "concurrent-merge-race" sub-bullet in Step 2.E (two review
   sessions racing each other on the same PR). Here the racing pair is a **watchdog** and a
   **normal review/todo dispatch**, and the race is entirely on the ClickUp comment thread, not
   on git state — a `git status --short` check would show nothing (no worktree involved for a
   pure diagnosis-and-reconcile watchdog run).

## Key Concepts

- **Verification window**: the wall-clock gap between a watchdog's STEP 1 fetch and its STEP 5
  POST, often several minutes for a task requiring `gh pr view`, file content diffing, and
  build/gate re-runs.
- **Redundant confirmation comment**: a watchdog comment that restates a conclusion a sibling
  session already posted to the same task, violating the ClickUp writing-style rule ("ONE
  comment per event").

## Architecture / Mechanism

Orchestration dispatches todo/review/watchdog agents concurrently across tasks, and apparently
also concurrently onto the *same* task when a watchdog fires while a normal dispatch is already
in flight (both were legitimately triggered — the watchdog by loop-count, the review dispatch by
the task sitting at `review`). Neither session is aware of the other. A review dispatch that
completes a merge + ClickUp update mid-way through a watchdog's independent verification produces
two near-simultaneous, non-contradictory but redundant comments.

## Implications for Jengo

Every future watchdog session doing multi-minute verification (PR checks, code greps, builds)
before its final POST is exposed to this race. The fix is procedural, not code-level: re-fetch
comments immediately before POSTing, not just at STEP 1.

## Connections to Existing Knowledge

- [[watchdog-dangling-knowledge-doc-citations]] — the watchdog prompt's STEP 1.6b and Step 2.E
  cite `watchdog-live-concurrent-session-detection-before-worktree-edit.md` and
  `concurrent-review-merge-race-second-session-finds-work-already-done.md` respectively as
  precedent for adjacent races (worktree-edit race, review-vs-review merge race); as of this
  writing neither file exists on disk. This doc does not fabricate their contents — it only
  documents the distinct ClickUp-comment race this session actually hit (watchdog vs. a normal
  review/todo dispatch, no worktree involved). A future session with a live occurrence matching
  either of those two citations should backfill them for real rather than inferring from this doc.

## Actionable Takeaways

- Added STEP 4.5 to `BuildWatchdogPrompt` in `jengo-agi/Services/AgentCoordinator.cs`: re-GET
  `/task/{{taskId}}/comment` immediately before POSTing the diagnosis comment. If a new comment
  already reports the same conclusion, stand down instead of duplicating; if it adds nothing new,
  post at most a short addendum with genuinely new information only.
- No code fix needed elsewhere — the end state (status reconciled to `testing`) was correct
  either way; the only cost was one redundant, if informative, ClickUp comment.

## Second occurrence (2026-08-04, task 869edht73, a client Insights)

Confirms the pattern with a different racing pair: not two review sessions, but a watchdog vs.
the **original implementer session finishing its own round-3 fix**. STEP 1's fetch found the task
at `todo` with 4 comments, the last one CHANGES REQUESTED with no fix posted yet (matching STEP
2.K's "unaddressed single round" shape). STEP 1.6a's PR check then found the fix commit
(`d9fccd83`) already pushed and the worktree clean — the implementer had already finished the
code-side work by the time the watchdog started, but its ClickUp comment + status PUT landed only
~10-15 minutes later, mid-way through the watchdog's own build/test verification. STEP 4.5's
re-fetch caught the new comment before POSTing; since the watchdog had independently done things
the sibling comment didn't mention (merged the PR into `develop`, and found+closed an unrelated
**stray duplicate PR #826** — same fix, opened 8 minutes before #828, never referenced anywhere in
ClickUp), a short addendum comment was correct rather than standing down silently.

Takeaway beyond the original doc: STEP 1.6a's "list PRs for this task ID, don't trust a clean
worktree" check should be run un-conditionally as **`--state all`**, not just open — a genuinely
duplicate, ClickUp-unlinked PR (opened by an earlier, differently-branched attempt) can sit
alongside the one referenced in comments indefinitely, since nothing in the normal review/todo
flow ever lists all PRs for a task, only the one URL a comment happens to mention. STEP 2.B
(duplicate-PR check) is written as a general watchdog step but is easy to skip once STEP 1.6a's PR
search already found "the" PR — treat any STEP 1.6a search that returns >1 result as an automatic
STEP 2.B trigger, not an optional follow-up.

## Third occurrence (2026-08-15, task 869ehd2c5 round 2, a client Insights, PR #1048)

Confirms the pattern with a new variant of the racing pair: a watchdog vs. a **human reviewer**
(the owner himself) doing a normal live review pass, and a new signal that the race can outrun
even *read-only* verification work. STEP 1 found the task at `review`, PR #1048 OPEN/MERGEABLE/
CLEAN with zero reviews — a clean STEP 2.F/1.6a shape (implementer's fix looked complete against
the task's testing-failed bounce; worktree `C:/projects/a client-platform-869ehd2c5` was clean and
matched the PR's `headRefOid`, no live-edit signal per STEP 1.6b). Ran independent verification
entirely read-only — `dotnet build` (clean) then `dotnet test` on the affected project (1838/1838,
matching the PR's own claim exactly) — no writes to the worktree at any point. That verification
pass alone took a few minutes. A follow-up `ls`/`grep` on the worktree for `AGENT_PROGRESS.md`
(to read prior-session history) came back "not a git repository" — the entire worktree directory
had been deleted. `git worktree list` on the base repo confirmed the `869ehd2c5` entry was gone
entirely, not just clean. Re-fetching the ClickUp task (STEP 4.5, prompted by the surprise rather
than routine habit) showed status had flipped `review` → `testing` and a new comment existed:
the owner had reviewed and merged PR #1048 himself, independently verified the identical build/test
numbers, and moved the task to `testing` — all inside this session's own read-only verification
window. `gh pr view` confirmed `state: MERGED`. Stood down per STEP 1.5's terminal-state rule
(`testing` = human owns verification) with zero ClickUp writes — the sibling comment already
stated everything this session had independently found, so not even a short addendum was
warranted.

Takeaway beyond the first two occurrences: the racing session here didn't just commit+comment
(occurrences 1-2's shape) — it completed the *entire* worktree lifecycle (implement → PR already
existed → review → merge → move to `testing` → release worktree) inside the multi-minute window
of another session's **read-only** build/test verification. A worktree that vanishes mid-session
is not corruption or an error to work around — on this host it is a normal, fast completion
signal (worktree release is the last step of the standard operating model after a PR merges) and
should immediately trigger an out-of-band re-fetch of the ClickUp task, exactly like STEP 4.5
already prescribes before any POST. No code/procedure gap here: STEP 4.5 caught it exactly as
designed. The only sharpening is scope — STEP 4.5 says "re-fetch immediately before POSTing";
this instance shows the trigger can just as validly be "worktree state no longer makes sense"
discovered mid-verification, not only "I am about to POST now."
